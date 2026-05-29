from numpy import sqrt, mean
import nlopt
import pandas as pd
import BiomassPartitioning as biop
from pcse.engine import Engine

class ModelRerunner():
    """Reruns a given model with different values of the given par_names.
    
    Returns a pandas DataFrame with time-series simulation results of the model.
    
    WARNING: this class requires adaptation for different sets of par_names because
    the partitioning requires specific handling.
    """
    biomass_partitioning = None
    par_names = None
    model = None

    def __init__(self, params, par_names, wdp, agro, model_conf_fp, biomass_partitioning):
        self.biomass_partitioning = biomass_partitioning
        self.params = params
        self.par_names = par_names
        self.wdp = wdp
        self.agro = agro
        self.model_conf_fp = model_conf_fp

       
    def __call__(self, par_values):
        # Check if correct number of parameter values were provided
        if len(par_values) != len(self.par_names):
            msg = "Optimizing %i par_names, but %i values were provided!" % (len(self.par_names), len(par_values))
            raise RuntimeError(msg)
        
        # Clear any existing overrides
        self.params.clear_override()

        mapping = {}

        for i in range(0, len(self.par_names)):
            mapping[self.par_names[i]] = par_values[i]

        if(self.biomass_partitioning == True):
            FLTBpar = dict(FLTBa = mapping["FLTBa"], FLTBb = mapping["FLTBb"], FLTBc =mapping["FLTBc"], FLTBd =mapping["FLTBd"])
            FOTBpar = dict(FOTBa= mapping["FOTBa"], FOTBb=mapping["FOTBb"])
            FOTB, FLTB, FSTB = biop.compute_partition_functions(FOTBpar=FOTBpar, FLTBpar=FLTBpar, warn=False)

            mapping["FLTB"] = FLTB
            mapping["FOTB"] = FOTB
            mapping["FSTB"] = FSTB
            for parname, value in mapping.items():
                if parname in ["FLTBa", "FLTBb", "FLTBc", "FLTBd", "FOTBa", "FOTBb"]:
                    pass
                else:
                    self.params.set_override(parname, value)

            mapping.pop("FLTBa")
            mapping.pop("FLTBb")
            mapping.pop("FLTBc")
            mapping.pop("FLTBd")
            mapping.pop("FOTBa")
            mapping.pop("FOTBb")
        else:
            for parname, value in mapping.items():
                self.params.set_override(parname, value)
                  
        # Run the model with given parameter values
        wofost = Engine(self.params, self.wdp, agromanagement = self.agro, config = self.model_conf_fp)
        wofost.run_till_terminate()
        df = pd.DataFrame(wofost.get_output())
        df["Wtot"] = df.WSO + df.WST + df.WLV
        df.index = pd.to_datetime(df.day)
        return df

class ObjectiveFunctionCalculator():
    """Computes the objective function.
    
    This class runs the simulation model with given parameter values and returns the objective
    function as the sum of squared difference between observed and simulated variables weighted by
    the value in variable_weights.
    
    All variables are first normalized on the mean of the observations.
    """

    variable_mapping = None
    variable_weights = None
    
    def __init__(self, model_conf_fp, params, wdp, agro, observations, date_name_obs, par_names, variable_mapping, variable_weights, biomass_partitioning = False):
        self.modelrerunner = ModelRerunner(params, par_names, wdp, agro, model_conf_fp, biomass_partitioning)
        self.df_observations = observations
        self.df_observations = self.df_observations.set_index(date_name_obs)
        self.date_name_obs = date_name_obs
        self.n_calls = 0
        self.par_names = par_names
        self.variable_mapping = variable_mapping
        self.variable_weights = variable_weights
       
    def __call__(self, par_values, grad=None):
        """Runs the model and computes the objective function for given par_values.
        
        The input parameter 'grad' must be defined in the function call, but is only
        required for optimization methods where analytical gradients can be computed.
        """
        self.n_calls += 1
        print(".", end="")
        
        # Run the model and collect output
        wofost_cols = list(self.variable_mapping.values())
        self.df_simulations = self.modelrerunner(par_values)
        self.df_simulations = self.df_simulations[wofost_cols]

        observation_cols = list(self.variable_mapping.keys())
        self.df_observations = self.df_observations[observation_cols]
        
        # compute the differences by subtracting the DataFrames
        # Note that the dataframes automatically join on the index (dates)
        weighted_RMSE = 0.
        for obs_column_name, wofost_col_name in self.variable_mapping.items():
            mean_value = self.df_observations[obs_column_name].mean()
            differences = self.df_simulations[wofost_col_name] - self.df_observations[obs_column_name]
            RMSE = sqrt(mean((differences/mean_value)**2))
            weighted_RMSE += RMSE * self.variable_weights[obs_column_name]            
        return weighted_RMSE

def run_optimizer(model_conf_fp, par_names, params, wdp, agro, df_obs, date_name_obs, optimizer, start_values, variable_mapping, variable_weights, lower_boundary, upper_boundary, init_step_size, tolerance, max_eval, biomass_partitioning = False):

    # Set the random seed to have predictable sequences
    nlopt.srand(19730703)

    # Start optimizer with designated optimizer and pars
    opt = nlopt.opt(optimizer, len(start_values))

    # Start the object function calculator
    objfunc_calculator = ObjectiveFunctionCalculator(model_conf_fp, params, wdp, agro, df_obs, date_name_obs, par_names, variable_mapping, variable_weights, biomass_partitioning)

    # Assign the objective function calculator
    opt.set_min_objective(objfunc_calculator)

    # lower bounds of par_names values
    opt.set_lower_bounds(lower_boundary)

    # upper bounds of par_names values
    opt.set_upper_bounds(upper_boundary)
 
    # the initial step size to compute numerical gradients
    opt.set_initial_step(init_step_size)
   
    # Maximum number of evaluations allowed
    opt.set_maxeval(max_eval)
    
    # Relative tolerance for convergence
    opt.set_ftol_rel(tolerance)
   
    # Start optimizer
    x = opt.optimize(start_values)

    print("\nminimum value = ",  opt.last_optimum_value())
    print("result code = ", opt.last_optimize_result())
    print("With %i function calls" % objfunc_calculator.n_calls)
    print("Retrieved values:")

    for i in range(0, len(par_names)):
        print(f"{par_names[i]}: f{x[i]}")

    return x
