#this file is used to process the raw plot specific data into more usuable units

#general preparation--------------------------------------------------------------------------------------
setwd("~/Phd/thesis/data rapport/data")
getwd()

#libraries
library(lubridate) 
library(plyr)
library(xlsx)
library(ggplot2)
library(basicTrendline) 
library(ggpubr)

#read rawdata files
rawdata2019<- read.xlsx("Plotspecific_raw.xlsx", sheetIndex = 2)
rawdata<- read.xlsx("Plotspecific_raw.xlsx", sheetIndex = 3)

#intermezzo generate a new equation for UWW to dry matter percentage-----------------------------------

#calculate dry matter perecentage measured in the oven
DMPerOven <- rawdata$Below_tu_DM / rawdata$Below_tu_FW * 100
rawdata$DMPerOven <- DMPerOven 

### making the UWW to DM% function per soil type 
#the trendlines give the new equations
#clayey
LOnly<- subset(rawdata, Location == "L") #filtered per location
Noshade <- subset(LOnly, Shadow != "S") #removed shade treatment, this removes all rows
trendline(
  Noshade$UWW.35_g, Noshade$DMPerOven, model = "line2P", summary = FALSE, 
  linecolor = "blue", show.pvalue = FALSE, CI.fill=FALSE, CI.color='white', text.col = "blue",
  xlab = "UWW", ylab = "oven DM %",main = "Clay",
  ylim=c(18,30), xlim = c(300,550))
legend("left",legend=c("Samples", "Trendline"), 
       col=c("black", "blue"), pch = 15, cex=0.8, bty='n')  #0.043839 *x + 5.8534 R2= 0.82424 

#sandy
LOnly<- subset(rawdata, Location == "L") #filtered per location
trendline(
  VOnly$UWW.35_g, VOnly$DMPerOven, model = "line2P", summary = FALSE, 
  linecolor = "blue", show.pvalue = FALSE, CI.fill=FALSE, CI.color='white', text.col = "blue",
  xlab = "UWW", ylab = "oven DM %",main = "Sand",
  ylim=c(18,30), xlim = c(300,550))
legend("left",legend=c("Samples", "Trendline"), 
       col=c("black", "blue"), pch = 15, cex=0.8, bty='n')      #0.049941 * X + 2.3524 R2=0.976

#2019--------------------------------------------------------------------------------------------------

#create new dataframes
PData <- 0  
FWtubers <-  0
SLW<-0
UWW5kg <- 0
nrtubers<-0
LeavesDW <- 0
DMpercentage <- 0
DWtubers_inter <- 0
DMper_Final <- 0
DWtubers_Final <- 0
UWW5kg_Final <- 0

#calculate the area of the plot
area <- rawdata2019$Plot_length * rawdata2019$Plot_width   #m2
#Multipliers for the subsamples
MultiplierAbove <- rawdata2019$TAG_FW/rawdata2019$Above_tt_FW
MultiplierLA <- rawdata2019$Above_le_FW/rawdata2019$LA_le_FW      
MultiplierBelow <- rawdata2019$TBG_FW/rawdata2019$Below_tt_FW
MultiplierTubers <- rawdata2019$Tubers_FW/rawdata2019$Below_tu_FW

#nr of stems per m2 based on all three types of measurements
NrStemsTotalm2 <- rawdata2019$Nr_stems_tt/area       #cm
NrStems50m2 <- rawdata2019$Nr_stems_50 * 2 /area    #cm
NrStems15m2 <- rawdata2019$Above_nr_st *(100/15) / area   #cm
#stem length per plot 
AVstemlen <-rowMeans(rawdata2019[,31:40],na.rm=TRUE)
Avstems<-rowSums(cbind(AVstemlen, rawdata2019$St_length_av),na.rm=TRUE)
Avstems[Avstems==0] <-NA   #cm  #only works if there arent values in both columns, which there shouldnt be
#FW&DW plant organs per m2
StemFW <- rawdata2019$Above_st_FW * MultiplierAbove / area      #g/m2
StemDW <- rawdata2019$Above_st_DW * MultiplierAbove / area      #g/m2
ReproFW <- rawdata2019$Above_fb_FW * MultiplierAbove / area      #g/m2 
ReproDW <- rawdata2019$Above_fl_DW * MultiplierAbove / area       #g/m2 
LeavesFW <- rawdata2019$Above_le_FW * MultiplierAbove / area     #g/m2
FWroots <- MultiplierBelow * rawdata2019$Below_ro_FW  /area # g/m2
DWroots <- MultiplierBelow  *  rawdata2019$Below_ro_DW / area #g/m2
for (i  in 1:length(rawdata2019$Above_le_DW)){  
  if (is.na(rawdata2019$Above_le_DW[i])) {
    LeavesDW[i] <- rawdata2019$LA_le_DW[i]* MultiplierLA[i] * MultiplierAbove[i]/area[i] #g/m2
  } else {
    LeavesDW[i] <- rawdata2019$Above_le_DW[i]*MultiplierAbove[i]/area[i]  #g/m2 
  }
}
#LAI 
LAI <- rawdata2019$LA_LA *0.0001 * MultiplierLA * MultiplierAbove / area   #m/m2
LAI[LAI=='NaN']<-0
#SLA/SLW
for (i  in 1:length(rawdata2019$LA_le_DW)){  
  if (is.na(rawdata2019$LA_le_DW[i])) {
    SLW[i] <- rawdata2019$Above_le_DW[i] * rawdata2019$LA_le_FW[i] / rawdata2019$Above_le_FW[i]/ rawdata2019$LA_LA [i]    #g/cm2
  } else {
    SLW[i] <- rawdata2019$LA_le_DW[i]  / rawdata2019$LA_LA  [i]                                               #g/cm2
  }
}  
SLW[SLW=="NaN"] <- 0
SLA <- 1/SLW                    # cm2/g
SLA[SLA=="Inf"]<-0

#tubers FW
#intermediate harvests
for (i  in 1:length(rawdata2019$Tubers_FW)){  
  if (is.na(rawdata2019$Tubers_FW[i])) {
    FWtubers[i] <- rawdata2019$TBG_FW[i]/rawdata2019$Below_tt_FW[i]  *  rawdata2019$Below_tu_FW[i]/area[i]  #g/m2 
  } else {
    FWtubers[i] <-  rawdata2019$Tubers_FW[i]/area[i]  #g/m2
  }
}

#final harvest
FW_Yield_35_t.ha <- rawdata2019$Yield_35.45_t.ha + rawdata2019$Yield_45.50_t.ha + rawdata2019$Yield_50.60_t.ha + rawdata2019$Yield.60_t.ha
FW_Yield_35_nr.m2 <- rawdata2019$Yield_35.45_nr.m2 + rawdata2019$Yield_45.50_nr.m2 + rawdata2019$Yield_50.60nr.m2 + rawdata2019$Yield.60_nr.m2
Tubers_discarded_t_ha  <-rawdata2019$green_t.ha + rawdata2019$rotten_t.ha + rawdata2019$growthissues_t.ha + rawdata2019$misshapen_t.ha
Tubers_discarded_nr_m2  <-rawdata2019$green_nr.m2 + rawdata2019$rotten_nr.m2 + rawdata2019$growthissues_nr.m2 + rawdata2019$misshapen_nr.m2
#combine yields
FWyield_inter <-  FWtubers  * 0.01  #t/ha
FWyield_Final <- FW_Yield_35_t.ha + rawdata2019$Yield_0.35_t.ha + Tubers_discarded_t_ha
FWyield<-pmax(FWyield_inter, FWyield_Final, na.rm=TRUE)
FWtubers<- FWyield * 1000 # kg/ha
#tubers DW per m2 
for (i  in 1:length(rawdata2019$Plot_length)){  
  if (is.na(rawdata2019$Below_UWW[i])) {
    UWW5kg[i] <-  rawdata2019$UWW[i]*5000/rawdata2019$Tubers_FW[i] #g/m2 
  } else {
    UWW5kg[i] <- rawdata2019$Below_UWW[i]*5000/rawdata2019$Below_tu_FW[i]
  }
}
UWW5kg[is.nan(UWW5kg)] <- 0

#aplly UWW equation per location
for (i  in 1:length(rawdata2019$Plot_length)){  
  if (rawdata2019$Location[i]== "L") {
    DMpercentage[i] <- 0.0438 * UWW5kg[i] +5.85 #UWW calculated based on the data itself
    DWtubers_inter[i] <- FWtubers[i]/100*DMpercentage[i] #kg/ha
    DMper_Final[i] <- rawdata2019$final_5kgDW.g.[i]/rawdata2019$final_5kgFW.g.[i]*100    
    UWW5kg_Final[i]<- (DMper_Final[i]+5.85)/0.0438  #UWW calculated based on the data itself
    DWtubers_Final[i] <- FWtubers[i]/100*DMper_Final[i] #kg/ha
  } else {
    DMpercentage[i] <- 0.049941 * UWW5kg[i] +2.3524 #nieuw zand
    DWtubers_inter[i] <- FWtubers[i]/100*DMpercentage[i] #kg/ha
    DMper_Final[i] <- rawdata2019$final_5kgDW.g.[i]/rawdata2019$final_5kgFW.g.[i]*100    #droge stof percentage
    DMpercentage[i] <- 0.049941 * UWW5kg[i] +2.3524 #nieuw zand
    DWtubers_Final[i] <- FWtubers[i]/100*DMper_Final[i] #kg/ha
  }
}

#combining
UWW5kg <- pmax(UWW5kg_Final, UWW5kg, na.rm=TRUE)
DWtubers <- pmax(DWtubers_Final,DWtubers_inter, na.rm=TRUE)
#number of tubers
for (i  in 1:length(rawdata2019$Nr_tubers)){  
  if (is.na(MultiplierBelow[i]) & is.na(MultiplierTubers[i])) {
    nrtubers[i] <-rawdata2019$Nr_tubers[i]/area[i]        #tubers/m2
  } else if (is.na(MultiplierBelow[i])) {
    nrtubers[i] <- MultiplierTubers[i] * rawdata2019$Below_nr_tu[i]/area [i] #tubers/m2
  } else  {
    nrtubers[i] <- MultiplierBelow[i]  *rawdata2019$Below_nr_tu[i]/area [i] #tubers/m2
  }
}
nr_tubers_final <- rawdata2019$Yield_0.35_nr.m2 + FW_Yield_35_nr.m2
nrtubers <- pmax(nrtubers, nr_tubers_final, na.rm=TRUE)

#make the dataframe
Date<- as.Date(dmy(rawdata2019$Date)) #fix the date format
PData <- rawdata2019 [,c(1:9, 13:21, 30:40, 67:83, 86)]

PData$StemFW <- StemFW*10#kg/ha
PData$StemDW <- StemDW*10#kg/ha
PData$ReproFW <- ReproFW *10#kg/ha
PData$ReproDW <- ReproDW*10#kg/ha
PData$LeavesFW <- LeavesFW *10#kg/ha
PData$LeavesDW <- LeavesDW*10#kg/ha
PData$tubersFW <- FWtubers
PData$tubersDW <- DWtubers #kg/ha
PData$rootsFW  <-FWroots *10#kg/ha
PData$rootsDW <- DWroots*10#kg/ha
PData$Avstems <- Avstems*0.01 #m2
PData$NrStemsTotal  <-NrStemsTotalm2
PData$NrStems50 <- NrStems50m2
PData$NrStems15 <-NrStems15m2
PData$SLA <- SLA # cm2/g
PData$SLW <- SLW  #g/cm2
PData$LAI <- LAI #m /m
PData$nrtubers <- nrtubers #tubers/m2       
PData$FWyield <- FWyield   #t/ha          
PData$FW_Yield_35_t.ha <- FW_Yield_35_t.ha 
PData$FW_Yield_35_nr.m2<- FW_Yield_35_nr.m2
PData$Tubers_discarded_t_ha <-  Tubers_discarded_t_ha 
PData$Tubers_discarded_nr_m2 <- Tubers_discarded_nr_m2


#2020-------------------------------------------------------------------------------------------------
area <- rawdata$Plot_length * rawdata$Plot_width   #m2

#Multipliers for the subsamples
MultiplierAbove <- rawdata$TAG_FW/rawdata$Above_tt_FW
MultiplierLA <- rawdata$Above_le_FW/rawdata$LA_le_FW      
MultiplierTubers <- rawdata$Tubers_FW/rawdata$Below_tu_FW

#total aboveground biomass
AboveBiomass <- rawdata$TAG_FW / area  #g/m2
#nr of stems per m2 based on the count in the 15% subsample
NrStems15m2 <- rawdata$Above_nr_st *(100/15) / area 
#FW&DW plant organs in g/m2
StemFW <- rawdata$Above_st_FW * MultiplierAbove / area      #g/m2
StemDW <- rawdata$Above_st_DW * MultiplierAbove / area      #g/m2
ReproFW <- rawdata$Above_fb_FW * MultiplierAbove / area      #g/m2 
ReproDW <- rawdata$Above_fl_DW * MultiplierAbove / area       #g/m2 
LeavesFW <- rawdata$Above_le_FW * MultiplierAbove / area     #g/m2
LeavesDW <- rawdata$Above_le_DW * MultiplierAbove / area     #g/m2 
#LAI in #m/m2
LAI <- rawdata$LA_LA *0.0001 * MultiplierLA * MultiplierAbove / area   #m/m2
#SLA/SLW in #g/cm2 or cm2/g
SLW <- rawdata$Above_le_DW * rawdata$LA_le_FW / rawdata$Above_le_FW / rawdata$LA_LA #g/cm2
#SLW[SLW=="NaN"] <- 0
SLA <- 1/SLW                    # cm2/g
#SLA[SLA=="Inf"]<-0

#final yield
#netto yield <35mm (FINAL YIELD ONLY) = marketable yield
FW_Yield_35_t.ha <- rawdata$Yield_35.45_t.ha + rawdata$Yield_45.50_t.ha + rawdata$Yield_50.60_t.ha + rawdata$Yield.60_t.ha
FW_Yield_35_nr.m2 <- rawdata$Yield_35.45_nr.m2 + rawdata$Yield_45.50_nr.m2 + rawdata$Yield_50.60nr.m2 + rawdata$Yield.60_nr.m2
#total discarded tubers (FINAL YIELD ONLY)
Tubers_discarded_t_ha  <-rawdata$green_t.ha + rawdata$rotten_t.ha + rawdata$growthissues_t.ha + rawdata$misshapen_t.ha
Tubers_discarded_nr_m2  <-rawdata$green_nr.m2 + rawdata$rotten_nr.m2 + rawdata$growthissues_nr.m2 + rawdata$misshapen_nr.m2
#FWyield in t/ha
FWyield_inter <-  rawdata$Tubers_FW / area  * 0.01  #t/ha for all intermediate yield
FWyield<-pmax(FWyield_inter, rawdata$Yield_gross_t.ha , na.rm=TRUE) # including final yield and deal with possible 0s
#FW tubers = a different version of yield in kg/ha 
FWtubers<- FWyield * 1000 # kg/ha

#DM by oven 
DMPerOven <- rawdata$Below_tu_DM / rawdata$Below_tu_FW * 100 #%
DWPerOven <- FWtubers/100 *DMPerOven #kg/ha

#DM UWW
UWW5kg_inter <- rawdata$Below_UWW *5000/rawdata$Below_tu_FW # UWW per 5 kg #this does not work
DMptubersTUWW <- 0
for (i  in 1:length(rawdata$Location)){  
  if (rawdata$Location[i] == "L") {
    DMptubersTUWW[i] <- 0.043719 * UWW5kg_inter[i] +5.8551 #nieuw klei
  } else {
    DMptubersTUWW[i] <- 0.049941 * UWW5kg_inter[i] +2.3524 #nieuw zand
  }
}
DWtubersTUWW<- FWtubers/100*DMptubersTUWW #kg/ha

#combine different DM%
DMpercentage  <- ifelse(is.na(DMPerOven),DMptubersTUWW, DMPerOven) #%    take oven when possible
DWtuber  <- ifelse(is.na(DWPerOven), DWtubersTUWW, DWPerOven) #kg/ha

#number of tubers
nrtubers_inter <- 0
for (i  in 1:length(rawdata$Nr_tubers)){  
  if (is.na(rawdata$Below_nr_tu[i])) {
    nrtubers_inter[i] <-rawdata$Nr_tubers[i]/area[i]        #tubers/m2
  } else  {
    nrtubers_inter[i] <- MultiplierTubers[i]  *rawdata$Below_nr_tu[i]/area [i] #tubers/m2
  }
}
#nrtubers_inter
nr_tubers_final <- rawdata$Yield_0.35_nr.m2 + FW_Yield_35_nr.m2 #amount of tubers in final harvest
nrtubers <- pmax(nrtubers_inter, nr_tubers_final, na.rm=TRUE)

#put data in dataframe
#Data frame with treatment names, and data that was not processed (height, SPAD, tuber info for final harvest)
AData <- rawdata [,c(1:9, 12:18, 39:42, 44:62)]
#Add in all the altered data

AData$NrStems15 <-NrStems15m2   #/m2
AData$StemFW <- StemFW*10     #kg/m2
AData$StemDW <- StemDW*10       #kg/m2
AData$ReproFW <- ReproFW *10         #kg/m2
AData$ReproDW <- ReproDW*10           #kg/m2
AData$LeavesFW <- LeavesFW *10        #kg/m2
AData$LeavesDW <- LeavesDW*10        #kg/m2
AData$SLA <- SLA # cm2/g
AData$SLW <- SLW  #g/cm2
AData$LAI <- LAI #m /m
AData$FW_Yield_35_t.ha <- FW_Yield_35_t.ha # t/ha
AData$FW_Yield_35_nr.m2 <- FW_Yield_35_nr.m2 #nr/m2
AData$Tubers_discarded_t_ha <- Tubers_discarded_t_ha  #t/ha
AData$Tubers_discarded_nr_m2 <-Tubers_discarded_nr_m2  #nr/m2
AData$FWyield <- FWyield   #t/ha   
AData$tubersFW <- FWtubers #kg/ha
AData$tubersDW <- DWtuber #kg/ha   
AData$tuberDMpercentage <- DMpercentage #percentage
AData$nrtubers_m2 <- nrtubers #tubers/m2       

### merge the data files-------------------------------------------------------------------------------------------------
result<- join(AData, PData,by = "Year", type = "full") 

###save the output---------------------------------------------------------------------------------

#save dataframe to excel
write.csv(result, 'Plotspecific_processed.csv') 
print("bottom reached")