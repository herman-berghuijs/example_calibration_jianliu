import matplotlib.pyplot as plt
import datetime
import pandas as pd
from scipy.interpolate import interp1d

class PlottingFunctions_02:
    kg2Mg = 1e-3
    cm2mm = 1e1
    
    def plot_output1(self, df_PP, df_WLP):
        fig, axs = plt.subplots(ncols=3, figsize=(18,8), sharex=True)
        axs[0].set_xlabel("Date")
        axs[1].set_xlabel("Date")
        axs[2].set_xlabel("Date")
        
        axs[0].set_ylabel("Total aboveground dry matter production (Mg ha $^{-1}$)")
        axs[1].set_ylabel("Grain dry matter (Mg ha$^{-1}$)")
        axs[2].set_ylabel("Leaf area index  (m${^2}$ m$^{-2}$)")
        
        axs[0].plot(df_PP.day, df_PP.TAGP * self.kg2Mg, label = "Potential conditions", color = 'blue')
        axs[0].plot(df_WLP.day, df_WLP.TAGP * self.kg2Mg, label = "Water limited conditions", color = 'red')
        axs[1].plot(df_PP.day, df_PP.TWSO * self.kg2Mg, label = "Potential conditions", color = 'blue')
        axs[1].plot(df_WLP.day, df_WLP.TWSO * self.kg2Mg, label = "Water limited conditions", color = 'red')
        axs[2].plot(df_PP.day, df_PP.LAI, label = "Potential conditions", color = 'blue')
        axs[2].plot(df_WLP.day, df_WLP.LAI, label = "Water limited conditions", color = 'red')
        
        axs[0].legend(loc = 'upper left')
        axs[1].legend(loc = 'upper left')
        axs[2].legend(loc = 'upper left')
        
        fig.autofmt_xdate()
    
    def plot_output2(self, df_PP, df_WLP):    
        fig2, axs2 = plt.subplots(ncols=2, figsize=(18,8), sharex=True)
        axs2[0].set_xlabel("Date")
        axs2[1].set_xlabel("Date")
        
        axs2[0].set_ylabel("Soil moisture content (-)")
        axs2[1].set_ylabel("Transpiration rate (mm d$^{-1}$)")
        axs2[0].plot(df_PP.day, df_PP.SM, label = "Potential conditions", color = 'blue')
        axs2[0].plot(df_WLP.day, df_WLP.SM, label = "Water limited conditions", color = 'red')
        axs2[1].plot(df_PP.day, df_PP.TRA * self.cm2mm, label = "Potential conditions", color = 'blue')
        axs2[1].plot(df_WLP.day, df_WLP.TRA * self.cm2mm, label = "Water limited conditions", color = 'red')    

class PlottingFunctions_02b:
    def visualize_CONDfromPF(self, CONDfromPF):
        pFs = []
        CONDs = []
        Ks = []
        for i in range(0, len(CONDfromPF)):
            if i % 2 == 0:
                pFs.append(CONDfromPF[i])
            else:
                CONDs.append(CONDfromPF[i])
                Ks.append(10 ** CONDfromPF[i])
        fig, axs = plt.subplots(1, 2, layout="constrained")
        for ax in axs:
            ax.set_ylim(-1, 7)
            ax.set_ylabel("pF ($^{10}$log(cm)")
        axs[0].set_xlabel(r"Hydraulic conductivity (cm d$^{-1}$)")
        axs[1].set_xlabel(r"Hydraulic conductivity $^{10}$log(cm d$^{-1}$)")
        axs[0].plot(Ks, pFs, 'ro-')
        axs[1].plot(CONDs, pFs, 'ro-')
    def visualize_SMfromPFWithCharacteristicSMs(self, SMfromPF, PFSaturation, PFFieldCapacity, PFWiltingPoint):
        pFs = []
        SMs = []
        for i in range(0, len(SMfromPF)):
            if i % 2 == 0:
                pFs.append(SMfromPF[i])
            else:
                SMs.append(SMfromPF[i])
        SMfromPF_interpolation_fun = interp1d(pFs, SMs)
        SMW = SMfromPF_interpolation_fun(PFWiltingPoint)
        SMFC = SMfromPF_interpolation_fun(PFFieldCapacity)
        SM0 = SMfromPF_interpolation_fun(PFSaturation)
        fig, ax = plt.subplots()
        ax.plot(SMs, pFs, 'r-')
        ax.plot([0, SM0], [PFSaturation, PFSaturation], "--", color="blue")
        ax.plot([0, SMFC], [PFFieldCapacity, PFFieldCapacity], "--", color="green")
        ax.plot([0, SMW], [PFWiltingPoint, PFWiltingPoint], "--", color="orange")
        ax.plot([SM0, SM0], [-2, PFSaturation], "--", color="blue")
        ax.plot([SMFC, SMFC], [-2, PFFieldCapacity], "--", color="green")
        ax.plot([SMW, SMW], [-2, PFWiltingPoint], "--", color="orange")
        ax.set_xlim(0, max(SMs) + 0.20)
        ax.set_ylim(-2, max(pFs) + 1)
        ax.set_xlabel(r"Soil moisture content (m$^{3}$ water m$^{-2}$ soil)")
        ax.set_ylabel("pF ($^{10}$log cm)")
        ax.text(SMW * 1.05, PFWiltingPoint * 1.05, r"(pF$_{\text{wp}}$, ${\theta}$$_{\text{wp}}$)", color='orange')
        ax.text(SMFC * 1.05, PFFieldCapacity * 1.05, r"(pF$_{\text{fc}}$, ${\theta}$$_{\text{fc}}$)", color='green')
        ax.text(SM0 * 1.05, PFSaturation * 1.05, r"(pF$_{\text{sat}}$, ${\theta}$$_{\text{sat}}$)", color='blue')

    def visualize_scalar_soilpars(self, SoilLayers):
        RHODs = []
        FSOMIs = []
        CNRatioSOMIs = []
        CRAIRCs = []
        zmin = 0
        zmins = []
        zmaxs = []
        zcentroids = []
        for SoilLayer in SoilLayers:
            RHODs.append(SoilLayer["RHOD"])
            FSOMIs.append(SoilLayer["FSOMI"])
            CNRatioSOMIs.append(SoilLayer["CNRatioSOMI"])
            CRAIRCs.append(SoilLayer["CRAIRC"])
            dz = SoilLayer["Thickness"]
            zmax = zmin + dz
            zcentroid = (zmin + zmax) / 2
            zcentroids.append(zcentroid)
            zmins.append(zmin)
            zmaxs.append(zmax)
            zmin = zmax
        fig, axs = plt.subplots(2, 2, layout="constrained", figsize=(6, 6))
        for i in range(0, 2):
            for j in range(0, 2):
                axs[i, j].set_xlabel("Depth (cm)")
                axs[i, j].set_xlim(0, max(zmaxs) + 10)
        axs[0, 0].set_ylabel("Bulk density\n(g soil cm$^{-3}$ soil)")
        axs[0, 1].set_ylabel("Initial soil organic matter fraction\n(g OM g$^{-1}$ soil)")
        axs[1, 0].set_ylabel("Initial C:N ratio soil organic matter\n(g C g$^{-1}$ N)")
        axs[1, 1].set_ylabel("Critical air fraction\n(cm$^{3}$ air cm$^{-3}$ pores)")
        axs[0, 0].set_ylim(0., 2.0)
        axs[0, 1].set_ylim(0., 0.1)
        axs[1, 0].set_ylim(0., 30.)
        axs[1, 1].set_ylim(0., 0.1)
        axs[0, 0].plot(zcentroids, RHODs, "r-o")
        axs[0, 1].plot(zcentroids, FSOMIs, "r-o")
        axs[1, 0].plot(zcentroids, CNRatioSOMIs, "r-o")
        axs[1, 1].plot(zcentroids, CRAIRCs, "r-o")
    def visualize_SMfromPF(self, SMfromPF):
        pFs = []
        SMs = []
        for i in range(0, len(SMfromPF)):
            if i%2 == 0:
                pFs.append(SMfromPF[i])
            else:
                SMs.append(SMfromPF[i])
        fig, ax = plt.subplots()
        ax.plot(SMs, pFs, 'ro-')
        ax.set_xlim(0, max(SMs) + 0.05)
        ax.set_ylim(-1, 7)
        ax.set_xlabel(r"Soil moisture content (m$^{3}$ water m$^{-2}$ soil)")
        ax.set_ylabel("pF ($^{10}$log cm)")

    def plot_crop_vars(self, df_pp, df_wl, df_wnl):
        df_pp["TABGW"] = df_pp.WLV + df_pp.WST + df_pp.WSO
        df_wl["TABGW"] = df_wl.WLV + df_wl.WST + df_wl.WSO
        df_wnl["TABGW"] = df_wnl.WLV + df_wnl.WST + df_wnl.WSO

        df_pp["NUPTABG"] = df_pp.NamountLV + df_pp.NamountST + df_pp.NamountSO
        df_wl["NUPTABG"] = df_wl.NamountLV + df_wl.NamountST + df_wl.NamountSO
        df_wnl["NUPTABG"] = df_wnl.NamountLV + df_wnl.NamountST + df_wnl.NamountSO
        kg_to_Mg = 1e-3
        fig, axs = plt.subplots(2, 2, figsize=(9.5, 9.5), layout="constrained")
        axs[0, 0].set_ylabel("Total aboveground dry matter\n(Mg DM ha$^{-1}$)")
        axs[0, 1].set_ylabel("Yield\n(Mg DM ha$^{-1}$)")
        axs[1, 0].set_ylabel("Leaf area index\n(m$^{2}$ leaf m$^{-2}$ ground)")
        axs[1, 1].set_ylabel("Crop aboveground N\n(kg N ha$^{-1}$)")

        axs[0, 0].plot(df_pp.day, df_pp.TABGW * kg_to_Mg, 'green', label="Potential")
        axs[0, 0].plot(df_wl.day, df_wl.TABGW * kg_to_Mg, 'blue', label="Water limited")
        axs[0, 0].plot(df_wnl.day, df_wnl.TABGW * kg_to_Mg, 'red', label="Water-and-nitrogen limited")
        axs[0, 1].plot(df_pp.day, df_pp.WSO * kg_to_Mg, 'green', label="Potential")
        axs[0, 1].plot(df_wl.day, df_wl.WSO * kg_to_Mg, 'blue', label="Water limited")
        axs[0, 1].plot(df_wnl.day, df_wnl.WSO * kg_to_Mg, 'red', label="Water-and-nitrogen limited")
        axs[1, 0].plot(df_pp.day, df_pp.LAI, 'green', label="Potential")
        axs[1, 0].plot(df_wl.day, df_wl.LAI, 'blue', label="Water limited")
        axs[1, 0].plot(df_wnl.day, df_wnl.LAI, 'red', label="Water-and-nitrogen limited")
        axs[1, 1].plot(df_pp.day, df_pp.NUPTABG, 'green', label="Potential")
        axs[1, 1].plot(df_wl.day, df_wl.NUPTABG, 'blue', label="Water limited")
        axs[1, 1].plot(df_wnl.day, df_wnl.NUPTABG, 'red', label="Water-and-nitrogen limited")
        for i in range(0, 2):
            for j in range(0, 2):
                axs[i, j].set_xlabel("Date")
                axs[i, j].legend(loc="upper left")
        fig.autofmt_xdate()

class PlottingFunctions_03:
    def plot_TSUM(self, df_meas_2019, df_sim_2019, df_meas_2020, df_sim_2020):
        fig, axs = plt.subplots(ncols = 2, nrows = 1, figsize=(9,8), layout = "tight")
        fig.suptitle("Growth cv Fontane in Vredepeel with default crop parameters")
        axs[0].set_title(2019)
        axs[1].set_title(2020)
        axs[0].set_xlim(datetime.date(2019,1,1), datetime.date(2019,12,31))
        axs[1].set_xlim(datetime.date(2020,1,1), datetime.date(2020,12,31))        
        
        for ax in axs:
            ax.set_xlabel("Date")
            ax.set_ylabel("Leaf area index (m${2}$ leaf m$^{-2}$ ground)")        
    
    def plot_LAI(self, df_meas_2019, df_sim_2019, df_meas_2020, df_sim_2020):
        fig, axs = plt.subplots(ncols = 2, nrows = 1, figsize=(9,4), layout = "tight")
        fig.suptitle("Growth cv Fontane in Vredepeel with default crop parameters")
        axs[0].set_title(2019)
        axs[1].set_title(2020)
        axs[0].set_xlim(datetime.date(2019,1,1), datetime.date(2019,12,31))
        axs[1].set_xlim(datetime.date(2020,1,1), datetime.date(2020,12,31))        
        axs[0].set_ylim(0,10)
        axs[1].set_ylim(0, 10)         
        
        for ax in axs:
            ax.set_xlabel("Date")
            ax.set_ylabel("Leaf area index (m${2}$ leaf m$^{-2}$ ground)")
        
        axs[0].plot(df_sim_2019.day, df_sim_2019.LAI, 'r-')
        axs[1].plot(df_sim_2020.day, df_sim_2020.LAI, 'r-')
        axs[0].plot(df_meas_2019.Date, df_meas_2019.LAI, 'ko')
        axs[1].plot(df_meas_2020.Date, df_meas_2020.LAI, 'ko')    
        fig.autofmt_xdate()          
        
    def plot_WSO(self, df_meas_2019, df_sim_2019, df_meas_2020, df_sim_2020):
        kg_to_Mg = 1e-3
        fig, axs = plt.subplots(ncols = 2, nrows = 1, figsize=(9,4), layout = "tight")
        fig.suptitle("Growth cv Fontane in Vredepeel with default crop parameters")
        axs[0].set_title(2019)
        axs[1].set_title(2020)
        axs[0].set_xlim(datetime.date(2019,1,1), datetime.date(2019,12,31))
        axs[1].set_xlim(datetime.date(2020,1,1), datetime.date(2020,12,31))
        
        for ax in axs:
            ax.set_xlabel("Date")
            ax.set_ylabel("Tuber dry matter amount (Mg DM ha$^{-1}$)")
            ax.set_ylim(0, 25)
        
        axs[0].plot(df_sim_2019.day, df_sim_2019.WSO * kg_to_Mg, 'r-')
        axs[1].plot(df_sim_2020.day, df_sim_2020.WSO * kg_to_Mg, 'r-')
        axs[0].plot(df_meas_2019.Date, df_meas_2019.tubersDW * kg_to_Mg, 'ko')
        axs[1].plot(df_meas_2020.Date, df_meas_2020.tubersDW * kg_to_Mg, 'ko')    
        fig.autofmt_xdate()

    def plot_total_dry_matter_one_year(self, df_meas, df_sim):
        df_meas["TotalDW"] = df_meas.tubersDW + df_meas.StemDW + df_meas.LeavesDW
        df_sim["Wtot"] = df_sim.WST + df_sim.WSO + df_sim.WST
        year = df_meas.Date.min().year
        kg_to_Mg = 1e-3
        fig, ax = plt.subplots(layout = "tight")
        fig.suptitle(f"Growth cv Fontane in Vredepeel in year {year}")  
        ax.set_xlim(datetime.date(year,1,1), datetime.date(year,12,31))
        ax.set_ylim(0, 25)
        ax.set_xlabel("Date")
        ax.set_ylabel("Total dry matter amount (Mg DM ha$^{-1}$)")
        ax.plot(df_meas.Date, df_meas.TotalDW * kg_to_Mg, 'ko')
        ax.plot(df_sim.day, df_sim.Wtot * kg_to_Mg, 'r-')
        fig.autofmt_xdate()

    def plot_total_dry_matter_one_year_old_vs_new(self, df_meas, df_sim, df_sim_old):
        df_meas["TotalDW"] = df_meas.tubersDW + df_meas.StemDW + df_meas.LeavesDW
        df_sim["Wtot"] = df_sim.WST + df_sim.WSO + df_sim.WST
        df_sim_old["Wtot"] = df_sim_old.WST + df_sim_old.WSO + df_sim_old.WST
        year = df_meas.Date.min().year
        kg_to_Mg = 1e-3
        fig, ax = plt.subplots(layout = "tight")
        fig.suptitle(f"Growth cv Fontane in Vredepeel in year {year}")  
        ax.set_xlim(datetime.date(year,1,1), datetime.date(year,12,31))
        ax.set_ylim(0, 30)
        ax.set_xlabel("Date")
        ax.set_ylabel("Total dry matter amount (Mg DM ha$^{-1}$)")
        ax.plot(df_meas.Date, df_meas.TotalDW * kg_to_Mg, 'ko')
        ax.plot(df_sim.day, df_sim.Wtot * kg_to_Mg, 'r-')
        ax.plot(df_sim_old.day, df_sim_old.Wtot * kg_to_Mg, 'b--')
        fig.autofmt_xdate()
        
    
    def plot_all_vars_one_year(self, df_meas, df_sim):
        year = df_meas.Date.min().year
        kg_to_Mg = 1e-3
        fig, axs = plt.subplots(ncols = 2, nrows = 2, figsize=(9,9), layout = "tight")
        fig.suptitle(f"Growth cv Fontane in Vredepeel in year {year}")   
        axs[0,0].set_xlim(datetime.date(year,1,1), datetime.date(year,12,31))
        axs[0,1].set_xlim(datetime.date(year,1,1), datetime.date(year,12,31))   
        axs[1,0].set_xlim(datetime.date(year,1,1), datetime.date(year,12,31))
        axs[1,1].set_xlim(datetime.date(year,1,1), datetime.date(year,12,31))               
        axs[0,0].set_ylim(0, 25)
        axs[0,1].set_ylim(0, 3)   
        axs[1,0].set_ylim(0, 3)
        axs[1,1].set_ylim(0, 10) 
        axs[0,0].set_xlabel("Date")
        axs[0,1].set_xlabel("Date")
        axs[1,0].set_xlabel("Date")
        axs[1,1].set_xlabel("Date")
        axs[0,0].set_ylabel("Tuber dry matter amount (Mg DM ha$^{-1}$)")
        axs[0,1].set_ylabel("Leaf dry matter amount (Mg DM ha$^{-1}$)")
        axs[1,0].set_ylabel("Stem dry matter amount (Mg DM ha$^{-1}$)")
        axs[1,1].set_ylabel("Leaf area index (m${2}$ leaf m$^{-2}$ ground)") 
        axs[0,0].plot(df_meas.Date, df_meas.tubersDW * kg_to_Mg, 'ko')
        axs[0,0].plot(df_sim.day, df_sim.WSO * kg_to_Mg, 'r-')        
        axs[0,1].plot(df_meas.Date, df_meas.LeavesDW * kg_to_Mg, 'ko')
        axs[0,1].plot(df_sim.day, df_sim.WLV * kg_to_Mg, 'r-')  
        axs[1,0].plot(df_meas.Date, df_meas.StemDW * kg_to_Mg, 'ko')
        axs[1,0].plot(df_sim.day, df_sim.WST * kg_to_Mg, 'r-')
        axs[1,1].plot(df_meas.Date, df_meas.LAI, 'ko')
        axs[1,1].plot(df_sim.day, df_sim.LAI, 'r-')                            
        fig.autofmt_xdate() 

    def plot_all_vars_one_year_oldnew(self, df_meas, df_sim, df_sim_old):
        year = df_meas.Date.min().year
        kg_to_Mg = 1e-3
        fig, axs = plt.subplots(ncols = 2, nrows = 2, figsize=(9,9), layout = "tight")
        fig.suptitle(f"Growth cv Fontane in Vredepeel in year {year}")   
        axs[0,0].set_xlim(datetime.date(year,1,1), datetime.date(year,12,31))
        axs[0,1].set_xlim(datetime.date(year,1,1), datetime.date(year,12,31))   
        axs[1,0].set_xlim(datetime.date(year,1,1), datetime.date(year,12,31))
        axs[1,1].set_xlim(datetime.date(year,1,1), datetime.date(year,12,31))               
        axs[0,0].set_ylim(0, 25)
        axs[0,1].set_ylim(0, 3)   
        axs[1,0].set_ylim(0, 3)
        axs[1,1].set_ylim(0, 10) 
        axs[0,0].set_xlabel("Date")
        axs[0,1].set_xlabel("Date")
        axs[1,0].set_xlabel("Date")
        axs[1,1].set_xlabel("Date")
        axs[0,0].set_ylabel("Tuber dry matter amount (Mg DM ha$^{-1}$)")
        axs[0,1].set_ylabel("Leaf dry matter amount (Mg DM ha$^{-1}$)")
        axs[1,0].set_ylabel("Stem dry matter amount (Mg DM ha$^{-1}$)")
        axs[1,1].set_ylabel("Leaf area index (m${2}$ leaf m$^{-2}$ ground)") 
        axs[0,0].plot(df_meas.Date, df_meas.tubersDW * kg_to_Mg, 'ko')
        axs[0,0].plot(df_sim.day, df_sim.WSO * kg_to_Mg, 'r-')        
        axs[0,0].plot(df_sim_old.day, df_sim_old.WSO * kg_to_Mg, 'b--')           
        axs[0,1].plot(df_meas.Date, df_meas.LeavesDW * kg_to_Mg, 'ko')
        axs[0,1].plot(df_sim.day, df_sim.WLV * kg_to_Mg, 'r-')  
        axs[0,1].plot(df_sim_old.day, df_sim_old.WLV * kg_to_Mg, 'b--')         
        axs[1,0].plot(df_meas.Date, df_meas.StemDW * kg_to_Mg, 'ko')
        axs[1,0].plot(df_sim.day, df_sim.WST * kg_to_Mg, 'r-')
        axs[1,0].plot(df_sim_old.day, df_sim_old.WST * kg_to_Mg, 'b--')        
        axs[1,1].plot(df_meas.Date, df_meas.LAI, 'ko')
        axs[1,1].plot(df_sim.day, df_sim.LAI, 'r-')                            
        axs[1,1].plot(df_sim_old.day, df_sim_old.LAI, 'b--')         
        fig.autofmt_xdate()         
                            
    def plot_WLV(self, df_meas_2019, df_sim_2019, df_meas_2020, df_sim_2020):
        kg_to_Mg = 1e-3
        fig, axs = plt.subplots(ncols = 2, nrows = 1, figsize=(9,4), layout = "tight")
        fig.suptitle("Growth cv Fontane in Vredepeel with default crop parameters")
        axs[0].set_title(2019)
        axs[1].set_title(2020)
        axs[0].set_xlim(datetime.date(2019,1,1), datetime.date(2019,12,31))
        axs[1].set_xlim(datetime.date(2020,1,1), datetime.date(2020,12,31))        
        
        for ax in axs:
            ax.set_xlabel("Date")
            ax.set_ylabel("Leaf dry matter amount (Mg DM ha$^{-1}$)")
            ax.set_ylim(0, 3)
        
        axs[0].plot(df_sim_2019.day, df_sim_2019.WLV * kg_to_Mg, 'r-')
        axs[1].plot(df_sim_2020.day, df_sim_2020.WLV * kg_to_Mg, 'r-')
        axs[0].plot(df_meas_2019.Date, df_meas_2019.LeavesDW * kg_to_Mg, 'ko')
        axs[1].plot(df_meas_2020.Date, df_meas_2020.LeavesDW * kg_to_Mg, 'ko')    
        fig.autofmt_xdate()   
    
    def plot_WST(self, df_meas_2019, df_sim_2019, df_meas_2020, df_sim_2020):
        kg_to_Mg = 1e-3
        fig, axs = plt.subplots(ncols = 2, nrows = 1, figsize=(9,4), layout = "tight")
        fig.suptitle("Growth cv Fontane in Vredepeel with default crop parameters")
        axs[0].set_title(2019)
        axs[1].set_title(2020)
        axs[0].set_xlim(datetime.date(2019,1,1), datetime.date(2019,12,31))
        axs[1].set_xlim(datetime.date(2020,1,1), datetime.date(2020,12,31))        
        
        for ax in axs:
            ax.set_xlabel("Date")
            ax.set_ylabel("Stem dry matter amount (Mg DM ha$^{-1}$)")
            ax.set_ylim(0, 3)
        
        axs[0].plot(df_sim_2019.day, df_sim_2019.WST * kg_to_Mg, 'r-')
        axs[1].plot(df_sim_2020.day, df_sim_2020.WST * kg_to_Mg, 'r-')
        axs[0].plot(df_meas_2019.Date, df_meas_2019.StemDW * kg_to_Mg, 'ko')
        axs[1].plot(df_meas_2020.Date, df_meas_2020.StemDW * kg_to_Mg, 'ko')    
        fig.autofmt_xdate()        

    def plot_biomass_partitioning_parameters(self, FLTB, FOTB, FSTB):
        fig, ax = plt.subplots(layout = "tight")
        ax.set_xlim(0,2.0)
        ax.set_ylim(0,1.1)
        ax.set_xlabel("Development stage (-)")
        ax.set_ylabel("Fraction of newly produced dry matter to organ (kg kg$^{-1}$)")

        xFLTB = []
        yFLTB = []
        xFSTB = []
        yFSTB = []
        xFOTB = []
        yFOTB = []

        for i in range(0, len(FLTB)):
            if i%2 == 0:
                xFLTB.append(FLTB[i])
                xFOTB.append(FOTB[i])
                xFSTB.append(FSTB[i])
            else:
                yFLTB.append(FLTB[i])
                yFOTB.append(FOTB[i])
                yFSTB.append(FSTB[i])

        ax.plot(xFLTB, yFLTB, "go-", label = "Leaves")
        ax.plot(xFSTB, yFSTB, "ro-", label = "Stems")
        ax.plot(xFOTB, yFOTB, "bo-", label = "Tubers")
        ax.legend()

    def plot_biomass_partitioning_parameters_lines(self, FLTB, FOTB, FSTB):
        fig, ax = plt.subplots(layout = "tight")
        ax.set_xlim(0,2.0)
        ax.set_ylim(0,1.1)
        ax.set_xlabel("Development stage (-)")
        ax.set_ylabel("Fraction of newly produced dry matter to organ (kg kg$^{-1}$)")

        xFLTB = []
        yFLTB = []
        xFSTB = []
        yFSTB = []
        xFOTB = []
        yFOTB = []

        for i in range(0, len(FLTB)):
            if i%2 == 0:
                xFLTB.append(FLTB[i])
                xFOTB.append(FOTB[i])
                xFSTB.append(FSTB[i])
            else:
                yFLTB.append(FLTB[i])
                yFOTB.append(FOTB[i])
                yFSTB.append(FSTB[i])

        ax.plot(xFLTB, yFLTB, "g-", label = "Leaves")
        ax.plot(xFSTB, yFSTB, "r-", label = "Stems")
        ax.plot(xFOTB, yFOTB, "b-", label = "Tubers")
        ax.legend()        

    def plot_AMAXTB(self, AMAXTB_old, AMAXTB_new):
        fig, ax = plt.subplots(layout = "tight")
        ax.set_xlim(0,2.0)
        ax.set_ylim(0,40)
        ax.set_xlabel("Development stage (-)")
        ax.set_ylabel("AMAX (kg CO$_{2}$ ha$^{-1}$ h$^{-1}$)")

        xAMAXTB_old = []
        yAMAXTB_old = []

        for i in range(0, len(AMAXTB_old)):
            if i%2 == 0:
                xAMAXTB_old.append(AMAXTB_old[i])
            else:
                yAMAXTB_old.append(AMAXTB_old[i])

        xAMAXTB_new = []
        yAMAXTB_new = []

        for i in range(0, len(AMAXTB_new)):
            if i%2 == 0:
                xAMAXTB_new.append(AMAXTB_new[i])
            else:
                yAMAXTB_new.append(AMAXTB_new[i])                        

        ax.plot(xAMAXTB_old, yAMAXTB_old, "bo--", label = "Boons-Prins et al. (1993)")
        ax.plot(xAMAXTB_new, yAMAXTB_new, "ro-", label = "Ten Den et al. (2020)")
        ax.legend()        

class PlottingFunctions_Assignment_03:
    def plot_all_vars_one_year_oldnew(self, cultivar, location, df_meas, df_sim, df_sim_old):
        year = df_meas.Date.min().year
        kg_to_Mg = 1e-3
        fig, axs = plt.subplots(ncols = 2, nrows = 2, figsize=(9,9), layout = "tight")
        fig.suptitle(f"Growth cv Fontane in {cultivar} in {location} in year {year}")   
        axs[0,0].set_xlim(datetime.date(year,1,1), datetime.date(year,12,31))
        axs[0,1].set_xlim(datetime.date(year,1,1), datetime.date(year,12,31))   
        axs[1,0].set_xlim(datetime.date(year,1,1), datetime.date(year,12,31))
        axs[1,1].set_xlim(datetime.date(year,1,1), datetime.date(year,12,31))               
        axs[0,0].set_ylim(0, 25)
        axs[0,1].set_ylim(0, 3)   
        axs[1,0].set_ylim(0, 3)
        axs[1,1].set_ylim(0, 10) 
        axs[0,0].set_xlabel("Date")
        axs[0,1].set_xlabel("Date")
        axs[1,0].set_xlabel("Date")
        axs[1,1].set_xlabel("Date")
        axs[0,0].set_ylabel("Tuber dry matter amount (Mg DM ha$^{-1}$)")
        axs[0,1].set_ylabel("Leaf dry matter amount (Mg DM ha$^{-1}$)")
        axs[1,0].set_ylabel("Stem dry matter amount (Mg DM ha$^{-1}$)")
        axs[1,1].set_ylabel("Leaf area index (m${2}$ leaf m$^{-2}$ ground)") 
        axs[0,0].plot(df_meas.Date, df_meas.tubersDW * kg_to_Mg, 'ko')
        axs[0,0].plot(df_sim.day, df_sim.WSO * kg_to_Mg, 'r-')        
        axs[0,0].plot(df_sim_old.day, df_sim_old.WSO * kg_to_Mg, 'b--')           
        axs[0,1].plot(df_meas.Date, df_meas.LeavesDW * kg_to_Mg, 'ko')
        axs[0,1].plot(df_sim.day, df_sim.WLV * kg_to_Mg, 'r-')  
        axs[0,1].plot(df_sim_old.day, df_sim_old.WLV * kg_to_Mg, 'b--')         
        axs[1,0].plot(df_meas.Date, df_meas.StemDW * kg_to_Mg, 'ko')
        axs[1,0].plot(df_sim.day, df_sim.WST * kg_to_Mg, 'r-')
        axs[1,0].plot(df_sim_old.day, df_sim_old.WST * kg_to_Mg, 'b--')        
        axs[1,1].plot(df_meas.Date, df_meas.LAI, 'ko')
        axs[1,1].plot(df_sim.day, df_sim.LAI, 'r-')                            
        axs[1,1].plot(df_sim_old.day, df_sim_old.LAI, 'b--')         
        fig.autofmt_xdate()   

class Plotting_functions_07:
    def plot_default_output(self, df_default, observations_for_DA, variables_for_DA_dict):
        variables_for_DA = list(variables_for_DA_dict.keys())
        if len(variables_for_DA) == 1:
            self.plot_default_output_1D(df_default, observations_for_DA, variables_for_DA_dict)
        else:
            self.plot_default_output_multipleD(df_default, observations_for_DA, variables_for_DA_dict)

    def plot_default_output_multipleD(self, df_default, observations_for_DA, variables_for_DA_dict):
        variables_for_DA = variables_for_DA_dict.keys()
        fig, axs = plt.subplots(nrows=1, ncols=len(variables_for_DA), figsize=(16, 6))

        for i, obs_var in enumerate(variables_for_DA):
            dates = []
            means = []
            sdevs = []
            for j, obs in enumerate(observations_for_DA):
                observation_for_DA = observations_for_DA[j]
                d = observation_for_DA["date"]
                mean = observation_for_DA["obs"][obs_var]["mean"]
                sdev = observation_for_DA["obs"][obs_var]["sdev"]
                dates.append(d)
                means.append(mean)
                sdevs.append(sdev)
            obs_var_name = variables_for_DA_dict[obs_var]["name"]
            axs[i].set_xlabel("Date")
            axs[i].set_ylabel(obs_var_name)
            axs[i].plot(df_default.day, df_default[obs_var], 'r-', label = "Default")
            axs[i].errorbar(dates, means, yerr=sdevs, fmt="ko")
            axs[i].legend()
        fig.autofmt_xdate()

    def plot_default_output_1D(self, df_default, observations_for_DA, variables_for_DA_dict):
        variables_for_DA = variables_for_DA_dict.keys()
        fig, ax = plt.subplots(nrows=1, ncols=len(variables_for_DA))

        for i, obs_var in enumerate(variables_for_DA):
            dates = []
            means = []
            sdevs = []
            for j, obs in enumerate(observations_for_DA):
                observation_for_DA = observations_for_DA[j]
                d = observation_for_DA["date"]
                mean = observation_for_DA["obs"][obs_var]["mean"]
                sdev = observation_for_DA["obs"][obs_var]["sdev"]
                dates.append(d)
                means.append(mean)
                sdevs.append(sdev)
            obs_var_name = variables_for_DA_dict[obs_var]["name"]
            ax.set_xlabel("Date")
            ax.set_ylabel(obs_var_name)
            ax.plot(df_default.day, df_default[obs_var], 'r-', label = "Default")
            ax.errorbar(dates, means, yerr=sdevs, fmt="ko")
            ax.legend()
        fig.autofmt_xdate()

    def parameter_distribution_histograms(self, override_parameters):
        fig2, axs2 = plt.subplots(nrows=2, ncols=2, figsize=(8, 6))
        for ax2, (par, distr) in zip(axs2.flatten(), override_parameters.items()):
            ax2.hist(distr)
            ax2.set_title(par)

    def parameter_distribution_histograms_2pars(self, override_parameters):
        fig2, axs2 = plt.subplots(nrows=1, ncols=2, figsize=(6, 6), layout = "tight")
        for ax2, (par, distr) in zip(axs2.flatten(), override_parameters.items()):
            ax2.hist(distr)
            ax2.set_xlabel(par)
            ax2.set_ylabel("Frequency")

    def plot_output_ensemble_with_DA(self, df_default, observations_for_DA, ensemble, variables_for_DA_dict):
        variables_for_DA = list(variables_for_DA_dict.keys())
        if len(variables_for_DA) == 1:
            self.plot_default_output_and_output_ensemble_with_DA_1D(df_default, observations_for_DA, ensemble, variables_for_DA_dict)
        else:
            self.plot_default_output_and_output_ensemble_with_DA_multipleD(df_default, observations_for_DA, ensemble, variables_for_DA_dict)

    def plot_output_ensemble_with_DA_multipleD(self, observations_for_DA, ensemble, variables_for_DA_dict):
        variables_for_DA = variables_for_DA_dict.keys()

        df_obs = pd.DataFrame()
        dates = []
        for observation_for_DA in observations_for_DA:
            dates.append(observation_for_DA['date'])
        df_obs["date"] = dates
        for obs_var in variables_for_DA:
            means = []
            sdevs = []
            for i, observation_for_DA in enumerate(observations_for_DA):
                means.append(observation_for_DA['obs'][obs_var]['mean'])
                sdevs.append(observation_for_DA['obs'][obs_var]['sdev'])
            df_obs[obs_var] = means
            df_obs[f"{obs_var}_sdev"] = sdevs

        results = []
        for member in ensemble:
            df_member = pd.DataFrame(member.get_output())
            results.append(df_member)
        fig3, axs3 = plt.subplots(nrows=len(variables_for_DA), ncols=1, figsize=(16, 16), sharex=True)
        for i, member_df in enumerate(results):
            for j, obs_var in enumerate(variables_for_DA):
                obs_var_name = variables_for_DA_dict[obs_var]["name"]
                if i == 0:
                    axs3[j].plot(member_df.day, member_df[obs_var], "k:", label = "Ensemble member")
                else:
                    axs3[j].plot(member_df.day, member_df[obs_var], "k:")
                axs3[j].errorbar(df_obs.date,
                                 df_obs[obs_var],
                                 yerr=df_obs[f"{obs_var}_sdev"],
                                 fmt="o")
                axs3[j].set_xlabel("Date")
                axs3[j].set_ylabel(obs_var_name)
        fig3.autofmt_xdate()
        return fig3, axs3

    def plot_output_ensemble_with_DA_1D(self, observations_for_DA, ensemble, variables_for_DA_dict):
        variables_for_DA = variables_for_DA_dict.keys()

        df_obs = pd.DataFrame()
        dates = []
        for observation_for_DA in observations_for_DA:
            dates.append(observation_for_DA['date'])
        df_obs["date"] = dates
        for obs_var in variables_for_DA:
            means = []
            sdevs = []
            for i, observation_for_DA in enumerate(observations_for_DA):
                means.append(observation_for_DA['obs'][obs_var]['mean'])
                sdevs.append(observation_for_DA['obs'][obs_var]['sdev'])
            df_obs[obs_var] = means
            df_obs[f"{obs_var}_sdev"] = sdevs

        results = []
        for member in ensemble:
            df_member = pd.DataFrame(member.get_output())
            results.append(df_member)
        fig, ax = plt.subplots(nrows=len(variables_for_DA), ncols=1, figsize=(16, 8), sharex=True)
        for i, member_df in enumerate(results):
            for j, obs_var in enumerate(variables_for_DA):
                obs_var_name = variables_for_DA_dict[obs_var]["name"]
                if(i == 0):
                    ax.plot(member_df.day, member_df[obs_var], "k:", label = "Ensemble member")
                else:
                    ax.plot(member_df.day, member_df[obs_var], "k:")
                ax.errorbar(df_obs.date,
                                 df_obs[obs_var],
                                 yerr=df_obs[f"{obs_var}_sdev"],
                                 fmt="o")
                ax.set_xlabel("Date")
                ax.set_ylabel(obs_var_name)
        fig.autofmt_xdate()
        return fig, ax

    def plot_default_output_and_output_ensemble_with_DA_multipleD(self, df_default, observations_for_DA, ensemble, variables_for_DA_dict):
        fig, axs = self.plot_output_ensemble_with_DA_multipleD(observations_for_DA, ensemble, variables_for_DA_dict)
        variables_for_DA = variables_for_DA_dict.keys()

        for i, obs_var in enumerate(variables_for_DA):
            dates = []
            means = []
            sdevs = []
            for j, obs in enumerate(observations_for_DA):
                observation_for_DA = observations_for_DA[j]
                d = observation_for_DA["date"]
                mean = observation_for_DA["obs"][obs_var]["mean"]
                sdev = observation_for_DA["obs"][obs_var]["sdev"]
                dates.append(d)
                means.append(mean)
                sdevs.append(sdev)
            obs_var_name = variables_for_DA_dict[obs_var]["name"]
            axs[i].set_xlabel("Date")
            axs[i].set_ylabel(obs_var_name)
            axs[i].plot(df_default.day, df_default[obs_var], 'r-')
            axs[i].errorbar(dates, means, yerr=sdevs, fmt="ko")
        fig.autofmt_xdate()

    def plot_default_output_and_output_ensemble_with_DA_1D(self, df_default, observations_for_DA, ensemble, variables_for_DA_dict):
        fig, ax = self.plot_output_ensemble_with_DA_1D(observations_for_DA, ensemble, variables_for_DA_dict)
        variables_for_DA = variables_for_DA_dict.keys()

        for i, obs_var in enumerate(variables_for_DA):
            dates = []
            means = []
            sdevs = []
            for j, obs in enumerate(observations_for_DA):
                observation_for_DA = observations_for_DA[j]
                d = observation_for_DA["date"]
                mean = observation_for_DA["obs"][obs_var]["mean"]
                sdev = observation_for_DA["obs"][obs_var]["sdev"]
                dates.append(d)
                means.append(mean)
                sdevs.append(sdev)
            obs_var_name = variables_for_DA_dict[obs_var]["name"]
            ax.set_xlabel("Date")
            ax.set_ylabel(obs_var_name)
            ax.plot(df_default.day, df_default[obs_var], 'r-', label = 'Default')
            ax.errorbar(dates, means, yerr=sdevs, fmt="ko")
            ax.legend()
        fig.autofmt_xdate()
        
        