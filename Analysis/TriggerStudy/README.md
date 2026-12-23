# Files:

`trigEffPlots.py` - to create trigger efficiency plots for various datasets e.g. JetHT, SingleMuon, QCD+TTbar\
`compareEff.py` - to create comparison trigger efficiency plots  e.g. plots where trigger efficiencies for JetHT, SingleMuon and combined QCD + TTbar are plotted on the same plot\
`fitTriggerEff.py` - to perform trigger efficiency curve fits and trigger scale factor calculations and plotting

# Preparing files for the trigger study:

1) Input files used in the trigger study were produced using following commands:
```
export CONDOR_OUTPUT=~/HHH/Condor_jobs
export SUFFIX = 46209c8

```
2016 data:
```
python submitJobs.py -y 2016 -o ${CONDOR_OUTPUT}/2016_${SUFFIX} -m 4000 -c all -d SingleMuon QCD TTbar XToYHTo6B -r PFHT900 PFJet450 --date_only
python submitJobs.py -y 2016 -o ${CONDOR_OUTPUT}/2016_${SUFFIX} -m 4000 -c all -d JetHT -r AK8PFJet200 PFHT475 -t PFHT900 PFJet450 --date_only

```
2016APV data:
```
python submitJobs.py -y 2016APV -o ${CONDOR_OUTPUT}/2016APV_${SUFFIX} -m 4000 -c all -d SingleMuon QCD TTbar XToYHTo6B -r PFHT900 PFJet450 --date_only
python submitJobs.py -y 2016APV -o ${CONDOR_OUTPUT}/2016APV_${SUFFIX} -m 4000 -c all -d JetHT -r AK8PFJet200 PFHT475 -t PFHT900 PFJet450 --date_only

```
2017 data:
```
python submitJobs.py -y 2017 -o ${CONDOR_OUTPUT}/2017_${SUFFIX} -m 4000 -c all -d SingleMuon QCD TTbar XToYHTo6B -r PFHT1050 AK8PFJet500 PFJet500 --date_only
python submitJobs.py -y 2017 -o ${CONDOR_OUTPUT}/2017_${SUFFIX} -m 4000 -c all -d JetHT -r AK8PFJet200 PFHT510 -t PFHT1050 AK8PFJet500 PFJet500 --date_only

```
2018 data:
```
python submitJobs.py -y 2018 -o ${CONDOR_OUTPUT}/2018_${SUFFIX} -m 4000 -c all -d SingleMuon QCD TTbar XToYHTo6B -r PFHT1050 AK8PFJet500 PFJet500 --date_only
python submitJobs.py -y 2018 -o ${CONDOR_OUTPUT}/2018_${SUFFIX} -m 4000 -c all -d JetHT -r AK8PFJet200 PFHT510 -t PFHT1050 AK8PFJet500 PFJet500 --date_only
```

2) Then the histograms for each dataset for each year were merged using the usual procedure, i.e., using the `combineHistograms.py` program:
```
export SUFFIX = 46209c8
export TIMESTAMP = 20260908
export YEAR = 2016, 2016APV, 2017 and 2018

```
```
python combineHistograms.py -y ${YEAR} -i ${CONDOR_OUTPUT}/${YEAR}_${SUFFIX}_${TIMESTAMP} -p JetHT SingleMuon QCD TTbar
python combineHistograms.py -y ${YEAR} -i ${CONDOR_OUTPUT}/${YEAR}_${SUFFIX}_${TIMESTAMP} -p XToYHTo6B --skip_norm
```

3) The resulting files were then transfered from `${CONDOR_OUTPUT}/${YEAR}_${SUFFIX}_${TIMESTAMP}/fit` folder to `/STORE/HHH/Histograms/${YEAR}/${TIMESTAMP}_${SUFFIX}/` folder (YEAR = 2016, 2016APV, 2017 and 2018)


# Performing the trigger study:

4) To create plots needed for the trigger studies, `trigEffPlots.py` program in `~/HHH/H3PO/Analysis/TriggerStudy/` folder was used:

2017 data:
```
python3 trigEffPlots.py -o 2017/20260908_46209c8/JetHT_TriggerEff -t /STORE/HHH/Histograms/2017/20260908_46209c8/JetHT_Histograms.root -l JetHT -b 8
python3 trigEffPlots.py -o 2017/20260908_46209c8/trigBias_SingleMuon -r /STORE/HHH/Histograms/2017/20260908_46209c8/SingleMuon_Histograms.root -l SingleMuon -b 8
python3 trigEffPlots.py -o 2017/20260908_46209c8/trigBias_NormalizedQCDPlusTTbar -r 2017/20260908_46209c8/QCDPlusTTbar_Histograms.root -l QCD+TTbar -b 8 -d

```
2016 data:
```
python3 trigEffPlots.py -o 2016/20260908_46209c8/JetHT_TriggerEff -t /STORE/HHH/Histograms/2016/20260908_46209c8/JetHT_Histograms.root -l JetHT -b 8
python3 trigEffPlots.py -o 2016/20260908_46209c8/trigBias_SingleMuon -r /STORE/HHH/Histograms/2016/20260908_46209c8/SingleMuon_Histograms.root -l SingleMuon -b 8
python3 trigEffPlots.py -o 2016/20260908_46209c8/trigBias_NormalizedQCDPlusTTbar -r 2016/20260908_46209c8/QCDPlusTTbar_Histograms.root -l QCD+TTbar -b 8 -d

```
2016APV data:
```
python3 trigEffPlots.py -o 2016APV/20260908_46209c8/JetHT_TriggerEff -t /STORE/HHH/Histograms/2016APV/20260908_46209c8/JetHT_Histograms.root -l JetHT -b 8
python3 trigEffPlots.py -o 2016APV/20260908_46209c8/trigBias_SingleMuon -r /STORE/HHH/Histograms/2016APV/20260908_46209c8/SingleMuon_Histograms.root -l SingleMuon -b 8
python3 trigEffPlots.py -o 2016APV/20260908_46209c8/trigBias_NormalizedQCDPlusTTbar -r 2016APV/20260908_46209c8/QCDPlusTTbar_Histograms.root -l QCD+TTbar -b 8 -d

```
2018 data:
```
python3 trigEffPlots.py -o 2018/20260908_46209c8/JetHT_TriggerEff -t /STORE/HHH/Histograms/2018/20260908_46209c8/JetHT_Histograms.root -l JetHT -b 8
python3 trigEffPlots.py -o 2018/20260908_46209c8/trigBias_SingleMuon -r /STORE/HHH/Histograms/2018/20260908_46209c8/SingleMuon_Histograms.root -l SingleMuon -b 8
python3 trigEffPlots.py -o 2018/20260908_46209c8/trigBias_NormalizedQCDPlusTTbar -r 2018/20260908_46209c8/QCDPlusTTbar_Histograms.root -l QCD+TTbar -b 8 -d

```

NOTE: `QCDPlusTTbar_Histograms.root` files were obtained by merging `TTbar_Histograms.root` and `QCD_Histograms.root` files from `/STORE/HHH/Histograms/YEAR/20260908_46209c8` folder for each year.

Output files (.pdf and .root) containing plots for each dataset (JetHT, SingleMuon and combined QCD + TTbar) for each year (2016, 2016APV, 2017 and 2018) are stored in corresponding subfolders in `~/HHH/H3PO/Analysis/TriggerStudy/YEAR/20260908_46209c8/` folder (where YEAR=2016, 2016APV, 2017 and 2018).


5) To create comparison efficiency plots for each year (where trigger efficiencies for JetHT, SingleMuon and combined QCD + TTbar are plotted on the same plot) `compareEff.py` program in `~/HHH/H3PO/Analysis/TriggerStudy/` folder was used:

2016:
```
python3 compareEff.py -d 2016/20260908_46209c8 -y 2016
```
The resulting plots are in the `~/HHH/H3PO/Analysis/TriggerStudy/2016/20260908_46209c8/comparisonPlots/` folder

2016APV:
```
python3 compareEff.py -d 2016APV/20260908_46209c8 -y 2016APV
```
The resulting plots are in the `~/HHH/H3PO/Analysis/TriggerStudy/2016APV/20260908_46209c8/comparisonPlots/` folder

2017:
```
python3 compareEff.py -d 2017/20260908_46209c8 -y 2017
```
The resulting plots are in the `~/HHH/H3PO/Analysis/TriggerStudy/2017/20260908_46209c8/comparisonPlots/` folder

2018:
```
python3 compareEff.py -d 2018/20260908_46209c8 -y 2018
```
The resulting plots are in the `~/HHH/H3PO/Analysis/TriggerStudy/2018/20260908_46209c8/comparisonPlots/` folder


# Improving the statistics by combining 2016 with 2016APV data and 2017 with 2018 data

6) Combining histograms from 2016+2016APV and 2017+2018 datasets:

Histograms from 2016 and 2016APV were combined for each dataset (JetHT, SingleMuon, QCD+TTbar) separately using `hadd` command. The resulting .root files (JetHT_Histograms.root, SingleMuon_Histograms.root and QCDPlusTTbar_Histograms.root) are stored in ~/HHH/H3PO/Analysis/TriggerStudy/2016_2016APV/20260908_46209c8/ folder.
The corresponding trigger efficiency plots were obtained in a similar way as in step 4) using commands:
```
python3 trigEffPlots.py -o 2016_2016APV/20260908_46209c8/JetHT_TriggerEff -t 2016_2016APV/20260908_46209c8/JetHT_Histograms.root -l JetHT -b 8
python3 trigEffPlots.py -o 2016_2016APV/20260908_46209c8/trigBias_SingleMuon -r 2016_2016APV/20260908_46209c8/SingleMuon_Histograms.root -l SingleMuon -b 8
python3 trigEffPlots.py -o 2016_2016APV/20260908_46209c8/trigBias_NormalizedQCDPlusTTbar -r 2016_2016APV/20260908_46209c8/QCDPlusTTbar_Histograms.root -l QCD+TTbar -b 8 -d

```
Output files (.pdf and .root) containing plots for datasets JetHT and SingleMuon are stored in corresponding subfolders in `~/HHH/H3PO/Analysis/TriggerStudy/2016_2016APV/20260908_46209c8/` folder.\
Output files (.pdf and .root) containing plots for combined dataset QCD + TTbar are stored in `~/HHH/H3PO/Analysis/TriggerStudy/2016_2016APV/20260908_46209c8/trigBias_NormalizedQCDPlusTTbar/divide_without_binomial_statistics/` folder.

The same was performed for the combined histograms from 2017 and 2018:
```
python3 trigEffPlots.py -o 2017_2018/20260908_46209c8/JetHT_TriggerEff -t 2017_2018/20260908_46209c8/JetHT_Histograms.root -l JetHT -b 8
python3 trigEffPlots.py -o 2017_2018/20260908_46209c8/trigBias_SingleMuon -r 2017_2018/20260908_46209c8/SingleMuon_Histograms.root -l SingleMuon -b 8
python3 trigEffPlots.py -o 2017_2018/20260908_46209c8/trigBias_NormalizedQCDPlusTTbar -r 2017_2018/20260908_46209c8/QCDPlusTTbar_Histograms.root -l QCD+TTbar -b 8 -d

```

Output files (.pdf and .root) containing plots for datasets JetHT and SingleMuon are stored in corresponding subfolders in `~/HHH/H3PO/Analysis/TriggerStudy/2017_2018/20260908_46209c8/` folder.\
Output files (.pdf and .root) containing plots for combined dataset QCD + TTbar are stored in `~/HHH/H3PO/Analysis/TriggerStudy/2017_2018/20260908_46209c8/trigBias_NormalizedQCDPlusTTbar/divide_without_binomial_statistics/` folder

7) To create comparison efficiency plots (where trigger efficiencies for JetHT, SingleMuon and combined QCD + TTbar are plotted on the same plot) for 2016+2016APV and 2017+2018, `compareEff.py` program in `~/HHH/H3PO/Analysis/TriggerStudy/` folder was used in the similar way as in step 5):

2016+2016APV:
```
python3 compareEff.py -d 2016_2016APV/20260908_46209c8 -y 2016_2016APV

```
The resulting plots are in the `~/HHH/H3PO/Analysis/TriggerStudy/2016_2016APV/20260908_46209c8/comparisonPlots/` folder

2017+2018:
```
python3 compareEff.py -d 2017_2018/20260908_46209c8 -y 2017_2018

```
The resulting plots are in the `~/HHH/H3PO/Analysis/TriggerStudy/2017_2018/20260908_46209c8/comparisonPlots/` folder

# Trigger efficiency curve fit and trigger scale factor calculation

8) Trigger efficiency curve fit was performed for (2016+2016APV) and (2017+2018) data. In both cases boosted and semiboosted channels were treated separately. Plots with merged Signal+Validation+Pass+Failed data were used for the fit.\
Fit formula: `func = Plateau/2 * (1 + erf((x - Threshold) / (sqrt(2) * Resolution)))`\
Parameter Plateau was fixed at 1.\
The range of the fit function for the semiboosted plots was 0-6000 GeV, while for the boosted plots the range was 650-6000 GeV to avoid the first point at 600 GeV which in some plots is unrealistic.

The fit was performed using `fitTriggerEff.py` program in `~/HHH/H3PO/Analysis/TriggerStudy/` folder using following commands:

2016+2016APV data:
```
python3 fitTriggerEff.py -d 2016_2016APV/20260908_46209c8 -y 2016_2016APV

```
Plots with fits are in files: `SR_VR_pass_fail_Joined_boosted_trigger_eff_fit_range_650_6000.png` (and .pdf) and `SR_VR_pass_fail_Joined_semiboosted_trigger_eff_fit_range_0_6000.png` (and .pdf) in the following folders:
- for SingleMuon data:  `~/HHH/H3PO/Analysis/TriggerStudy/2016_2016APV/20260908_46209c8/trigBias_SingleMuon/`
- for QCD+TTbar data:   `~/HHH/H3PO/Analysis/TriggerStudy/2016_2016APV/20260908_46209c8/trigBias_NormalizedQCDPlusTTbar/divide_without_binomial_statistics/`
- for JetHT data:       `~/HHH/H3PO/Analysis/TriggerStudy/2016_2016APV/20260908_46209c8/JetHT_TriggerEff/`


2017+2018 data:
```
python3 fitTriggerEff.py -d 2017_2018/20260908_46209c8 -y 2017_2018

```
Plots with fits are in files: `SR_VR_pass_fail_Joined_boosted_trigger_eff_fit_range_650_6000.png` (and .pdf) and `SR_VR_pass_fail_Joined_semiboosted_trigger_eff_fit_range_0_6000.png` (and .pdf) in the following folders:
- for SingleMuon data:  `~/HHH/H3PO/Analysis/TriggerStudy/2017_2018/20260908_46209c8/trigBias_SingleMuon/`
- for QCD+TTbar data:   `~/HHH/H3PO/Analysis/TriggerStudy/2017_2018/20260908_46209c8/trigBias_NormalizedQCDPlusTTbar/divide_without_binomial_statistics/`
- for JetHT data:       `~/HHH/H3PO/Analysis/TriggerStudy/2017_2018/20260908_46209c8/JetHT_TriggerEff/`

The program `fitTriggerEff.py` is also used to compare trigger efficiency fit functions for SingleMuon and QCD+TTbar by plotting them on the same plot and to calculate and produce plots of the trigger scale factor and its confidence interval for 2016+2016APV and 2017+2018 data.

for 2016+2016APV data:\
Trigger efficiency fit functions comparison plots are in files: `SingleMuon_vs_QCDTTbar_boosted_plot.png` (and .pdf) and `SingleMuon_vs_QCDTTbar_semiboosted_plot.png` (and .pdf) in the folder `~/HHH/H3PO/Analysis/TriggerStudy/2016_2016APV/20260908_46209c8/`\
Scale factor plots are in files: `Trigger_scale_factor_boosted.png` (and .pdf) and `Trigger_scale_factor_semiboosted.png` (and .pdf) in the folder `~/HHH/H3PO/Analysis/TriggerStudy/2016_2016APV/20260908_46209c8/`


for 2017+2018 data:\
Trigger efficiency fit functions comparison plots are in files: `SingleMuon_vs_QCDTTbar_boosted_plot.png` (and .pdf) and `SingleMuon_vs_QCDTTbar_semiboosted_plot.png` (and .pdf) in the folder `~/HHH/H3PO/Analysis/TriggerStudy/2017_2018/20260908_46209c8/`\
Scale factor plots are in files: `Trigger_scale_factor_boosted.png` (and .pdf) and `Trigger_scale_factor_semiboosted.png` (and .pdf) in the folder `~/HHH/H3PO/Analysis/TriggerStudy/2017_2018/20260908_46209c8/`


# Recalculating trigger scale factor using binomial statistics for QCD+TTbar data:

9) Trigger efficiency plots for QCD+TTbar data from 2016+2016APV and 2017+2018 (made in step 6) ) were redone by dividing histograms using binomial statistics (-dB option):

2016+2016APV:
```
python3 trigEffPlots.py -o 2016_2016APV/20260908_46209c8/trigBias_NormalizedQCDPlusTTbar -r 2016_2016APV/20260908_46209c8/QCDPlusTTbar_Histograms.root -l QCD+TTbar -b 8 -dB

```
Output files (.pdf and .root) containing plots for combined dataset QCD + TTbar are stored in `~/HHH/H3PO/Analysis/TriggerStudy/2016_2016APV/20260908_46209c8/trigBias_NormalizedQCDPlusTTbar/` folder.\

2017+2018:
```
python3 trigEffPlots.py -o 2017_2018/20260908_46209c8/trigBias_NormalizedQCDPlusTTbar -r 2017_2018/20260908_46209c8/QCDPlusTTbar_Histograms.root -l QCD+TTbar -b 8 -dB

```
Output files (.pdf and .root) containing plots for combined dataset QCD + TTbar are stored in `~/HHH/H3PO/Analysis/TriggerStudy/2017_2018/20260908_46209c8/trigBias_NormalizedQCDPlusTTbar/` folder.

10) Repeating step 7) but using QCD+TTbar plots with binomial statistics produced in step 9)\
To create comparison efficiency plots for 2016+2016APV and 2017+2018 the following commands were used:

2016+2016APV:
```
python3 compareEff.py -d 2016_2016APV/20260908_46209c8 -y 2016_2016APV -dB

```
The resulting plots are in the `~/HHH/H3PO/Analysis/TriggerStudy/2016_2016APV/20260908_46209c8/comparisonPlots/` folder and have `_binomial_errors` suffix in the filenames to tell them apart from the plots produced in step 7)

2017+2018:
```
python3 compareEff.py -d 2017_2018/20260908_46209c8 -y 2017_2018 -dB

```
The resulting plots are in the `~/HHH/H3PO/Analysis/TriggerStudy/2017_2018/20260908_46209c8/comparisonPlots/` folder and have `_binomial_errors` suffix in the filenames to tell them apart from the plots produced in step 7)

11) Repeating step 8) but for the QCD+TTbar data the binomial statistics was used.
 
Trigger efficiency curve fit was performed for (2016+2016APV) and (2017+2018) data. In both cases boosted and semiboosted channels were treated separately. Plots with merged Signal+Validation+Pass+Failed data were used for the fit.\
Fit formula: `func = Plateau/2 * (1 + erf((x - Threshold) / (sqrt(2) * Resolution)))`\
Parameter Plateau was fixed at 1.\
The range of the fit function for the semiboosted plots was 0-6000 GeV, while for the boosted plots the range was 650-6000 GeV to avoid the first point at 600 GeV which in some plots is unrealistic.

The fit was performed using `fitTriggerEff.py` program in `~/HHH/H3PO/Analysis/TriggerStudy/` folder using following commands:

2016+2016APV data:
```
python3 fitTriggerEff.py -d 2016_2016APV/20260908_46209c8 -y 2016_2016APV -dB

```
Plots with fits are in files: `SR_VR_pass_fail_Joined_boosted_trigger_eff_fit_range_650_6000_binomial_errors.png` (and .pdf) and `SR_VR_pass_fail_Joined_semiboosted_trigger_eff_fit_range_0_6000_binomial_errors.png` (and .pdf) in the following folders:
- for SingleMuon data:  `~/HHH/H3PO/Analysis/TriggerStudy/2016_2016APV/20260908_46209c8/trigBias_SingleMuon/`
- for QCD+TTbar data:   `~/HHH/H3PO/Analysis/TriggerStudy/2016_2016APV/20260908_46209c8/trigBias_NormalizedQCDPlusTTbar/`
- for JetHT data:       `~/HHH/H3PO/Analysis/TriggerStudy/2016_2016APV/20260908_46209c8/JetHT_TriggerEff/`

Also trigger efficiency fit functions comparison plots are in files: `SingleMuon_vs_QCDTTbar_boosted_plot_binomial_errors.png` (and .pdf) and `SingleMuon_vs_QCDTTbar_semiboosted_plot_binomial_errors.png` (and .pdf) in the folder `~/HHH/H3PO/Analysis/TriggerStudy/2016_2016APV/20260908_46209c8/`.

Plots of the trigger scale factor and its confidence interval are in files: `Trigger_scale_factor_boosted_binomial_errors.png` (and .pdf) and `Trigger_scale_factor_semiboosted_binomial_errors.png` (and .pdf) in the folder `~/HHH/H3PO/Analysis/TriggerStudy/2016_2016APV/20260908_46209c8/`

2017+2018 data:
```
python3 fitTriggerEff.py -d 2017_2018/20260908_46209c8 -y 2017_2018 -dB

```
Plots with fits are in files: `SR_VR_pass_fail_Joined_boosted_trigger_eff_fit_range_650_6000_binomial_errors.png` (and .pdf) and `SR_VR_pass_fail_Joined_semiboosted_trigger_eff_fit_range_0_6000_binomial_errors.png` (and .pdf) in the following folders:
- for SingleMuon data:  `~/HHH/H3PO/Analysis/TriggerStudy/2017_2018/20260908_46209c8/trigBias_SingleMuon/`
- for QCD+TTbar data:   `~/HHH/H3PO/Analysis/TriggerStudy/2017_2018/20260908_46209c8/trigBias_NormalizedQCDPlusTTbar/`
- for JetHT data:       `~/HHH/H3PO/Analysis/TriggerStudy/2017_2018/20260908_46209c8/JetHT_TriggerEff/`

Also trigger efficiency fit functions comparison plots are in files: `SingleMuon_vs_QCDTTbar_boosted_plot_binomial_errors.png` (and .pdf) and `SingleMuon_vs_QCDTTbar_semiboosted_plot_binomial_errors.png` (and .pdf) in the folder `~/HHH/H3PO/Analysis/TriggerStudy/2017_2018/20260908_46209c8/`

Plots of the trigger scale factor and its confidence interval are in files: `Trigger_scale_factor_boosted_binomial_errors.png` (and .pdf) and `Trigger_scale_factor_semiboosted_binomial_errors.png` (and .pdf) in the folder `~/HHH/H3PO/Analysis/TriggerStudy/2017_2018/20260908_46209c8/`
