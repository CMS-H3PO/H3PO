import os
import ROOT
from argparse import ArgumentParser
import numpy as np
from array import array


def fit_trigger_efficiency (file_path, object_name, binomialsuffix):
    # 1. Check if the file physically exists
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Error: The file '{file_path}' could not be found.")

    # 2. Open the ROOT file
    root_file = ROOT.TFile.Open(file_path, "READ")
    if not root_file or root_file.IsZombie():
        raise IOError(f"Error: Could not open ROOT file '{file_path}'.")

    # 3. Retrieve the TEfficiency object or histogram from the file
    eff = root_file.Get(object_name)
    if not eff:
        root_file.Close()
        raise KeyError(f"Error: Object '{object_name}' not found in '{file_path}'.")

    # Check if the extracted object is explicitly a TEfficiency object (for JetHT and SingleMuon) or TH1D object (for QCDTTbar)
    if ("JetHT" in file_path) or ("SingleMuon" in file_path):
        if not isinstance(eff, ROOT.TEfficiency):
            root_file.Close()
            raise TypeError(f"Error: '{object_name}' is a {type(eff)}, not a TEfficiency object.")
    if ("QCD" in file_path):
        if not isinstance(eff, ROOT.TH1D):
            root_file.Close()
            raise TypeError(f"Error: '{object_name}' is a {type(eff)}, not a TH1D object.")

    # Detach the object from the file directory so it stays in memory after closing the file
    eff.SetDirectory(0)
    root_file.Close()
    print ("Processing object :", object_name,  "  from file:", file_path)

    # 4. Set Range Parameters xmin and xmax for the fit range
    if isinstance(eff, ROOT.TEfficiency):
        h_total = eff.GetTotalHistogram()
        xmin = h_total.GetXaxis().GetXmin()
        xmax = h_total.GetXaxis().GetXmax()
        print("eff is a TEfficiency object")
    if isinstance(eff, ROOT.TH1D):
        xmin = eff.GetXaxis().GetXmin()
        xmax = eff.GetXaxis().GetXmax()
        print("eff is a TH1D object")

    if "semiboosted" in object_name:
        pass
    elif "boosted" in object_name:
        xmin = 650

    print("Fit range: xmin =", xmin, "    xmax =", xmax)
    print("\nFitting...")

    # 5. Define the fit function
    # Formula: Plateau/2 * (1 + erf((x - Threshold) / (sqrt(2) * Resolution)))
    fit_func = ROOT.TF1("fit_func", "[0]/2.0 * (1.0 + TMath::Erf((x - [1]) / (TMath::Sqrt(2.0) * [2])))", xmin, xmax)

    # Set reasonable initial parameters: [0]=Plateau, [1]=Threshold, [2]=Resolution
    fit_func.SetParameters(1.0, 1500.0, 2000.0)
    fit_func.SetParNames("Plateau", "Threshold", "Resolution")
    #Fix parameter [0] ("Plateau") to 1
    fit_func.FixParameter(0, 1.0);

    # Setting boundary constraints
    fit_func.SetParLimits(1, 0.0, 6000.0)
    fit_func.SetParLimits(2, 0.1, 4000.0)

    # 6. Perform the fit
    # "S" returns the TFitResult pointer, "R" forces the use of the specified TF1 range
    fit_result = eff.Fit(fit_func, "SR")
    print("\n    Fit stats:")
    print("Fit status (0 is OK):", fit_result.Status())
    print("Fit-function chi-square:", fit_func.GetChisquare())
    print("Degrees of freedom:", fit_func.GetNDF())
    print("Number of fit points:", fit_func.GetNumberFitPoints())
    print("    Results:")
    print("Plateau:", fit_result.Parameter(0))
    print("Threshold:", fit_result.Parameter(1), "+/-", fit_result.ParError(1), "  GeV")
    print("Resolution:", fit_result.Parameter(2), "+/-", fit_result.ParError(2), "  GeV")
    print("\n------------------------------------------------------------------------------\n")

    # 7. Visualization & Plot Construction
    canvas = ROOT.TCanvas("canvas", "Trigger Turn-On Fit", 800, 600)
    canvas.SetGrid()

    eff.SetMarkerStyle(20)
    eff.SetMarkerSize(0.9)
    eff.SetMarkerColor(ROOT.kBlack)
    eff.SetLineColor(ROOT.kBlack)

    # 'A' draws axes layout framework, 'P' renders markers with asymmetric Clopper-Pearson bars
    if isinstance(eff, ROOT.TEfficiency):
        eff.Draw("AP")
    if isinstance(eff, ROOT.TH1D):
        eff.Draw()

    # Customize the fit line style
    fit_func.SetLineColor(ROOT.kRed)
    fit_func.SetLineWidth(3)
    fit_func.Draw("SAME")

    ltx = ROOT.TLatex()
    ltx.SetNDC()
    ltx.SetTextFont(62)
    ltx.SetTextSize(0.04)
    ltx.SetTextAlign(10)
    x_desc = ROOT.gStyle.GetPadLeftMargin()+0.03
    y_desc = 1.0 - ROOT.gStyle.GetPadTopMargin()
    if "semiboosted" in object_name:
        title = "Signal + Validation Region, Semiboosted"
    elif "boosted" in object_name:
        title = "Signal + Validation Region, Boosted"

    ltx.DrawLatex(x_desc, y_desc, title)

    # Save output plots to disk
    folder = os.path.dirname(file_path)

    if "semiboosted" in object_name:
        filename = f"SR_VR_pass_fail_Joined_semiboosted_trigger_eff_fit_range_{int(xmin)}_{int(xmax)}{binomialsuffix}"
    elif "boosted" in object_name:
        filename = f"SR_VR_pass_fail_Joined_boosted_trigger_eff_fit_range_{int(xmin)}_{int(xmax)}{binomialsuffix}"
    canvas.SaveAs(f"{folder}/{filename}.pdf")
    canvas.SaveAs(f"{folder}/{filename}.png")

    # Return the standalone object references to prevent Python's garbage collector from erasing them
    return fit_func, fit_result

###########################################################################################################

def sf_curve_and_uncertainty(fit_data_result, fit_data_func, fit_sim_result, fit_sim_func, folder, ch, binomialsuffix):
# fit_data_result is ROOT.TFitResultPtr object that provides access to the results of the trigger efficiency fit for data (SingleMuon)
# fit_data_func is fitted function describing the trigger efficiency for data (SingleMuon)
# fit_sim_result is ROOT.TFitResultPtr object that provides access to the results of the  trigger efficiency fit for simulation (QCDPlusTTbar)
# fit_sim_func is fitted function describing the trigger efficiency for simulation (QCDPlusTTbar)
# folder is a folder where scale factor plot will be saved
# ch is channel, i.e., boosted or semiboosted
# binomialsuffix is a suffix to file names if QCD+TTbar dataset is treated with binomial statistics (if program is called with -dB argument)

# Fine grid for evaluating the fitted functions
    xmin = 0
    xmax = 6000
    x_values = np.linspace(xmin, xmax, 500)

# Convert to C-compatible double arrays for ROOT
    x_array = array('d', x_values)

    n = len(x_values)

# Arrays to hold the confidence-interval half-widths
    ci_data = array('d', [0.0] * n)
    ci_sim = array('d', [0.0] * n)

# Obtain the underlying TFitResult objects
    result_data = fit_data_result.Get()
    result_sim = fit_sim_result.Get()

# Set confidence level to  1-sigma
    cl = 0.6827

    result_data.GetConfidenceIntervals(n, 1, 1, x_array, ci_data, cl, False)
    result_sim.GetConfidenceIntervals(n, 1, 1, x_array, ci_sim, cl, False)

# Convert to NumPy arrays
    sigma_data = np.array(ci_data)  # sigma_data[i] is the one-sigma uncertainty on the fitted data efficiency at x_values[i]
    sigma_sim = np.array(ci_sim)    # sigma_sim[i] is the one-sigma uncertainty on the fitted simulation efficiency at x_values[i]

# Evaluate fitted efficiencies for data and simulation on the same grid
    eps_data = np.array([
        fit_data_func.Eval(float(x)) for x in x_values
    ])

    eps_sim = np.array([
        fit_sim_func.Eval(float(x)) for x in x_values
    ])

# Avoid division by zero or very small value of simulated efficiency
    valid = eps_sim > 1e-10

# Initialize output arrays
    sf = np.full(n, np.nan)
    sigma_sf = np.full(n, np.nan)

# Scale factor
    sf[valid] = eps_data[valid] / eps_sim[valid]

# Propagate fit uncertainties
    sigma_sf[valid] = np.sqrt(
        sigma_data[valid]**2 / eps_sim[valid]**2
        + eps_data[valid]**2 * sigma_sim[valid]**2
        / eps_sim[valid]**4
    )

# Plotting the efficiency curve with uncertaity band

# Keep only valid points
    validplot = (
        np.isfinite(x_values)
        & np.isfinite(sf)
        & np.isfinite(sigma_sf)
    )

    x_plot = x_values[validplot]
    sf_plot = sf[validplot]
    err_plot = sigma_sf[validplot]

    n = len(x_plot)

# Create the uncertainty band
    sf_band = ROOT.TGraphAsymmErrors(n)

    for i in range(n):
        sf_band.SetPoint(i, float(x_plot[i]), float(sf_plot[i]))

    # Symmetric one-sigma uncertainty
        sf_band.SetPointError(
            i,
            0.0,                  # Lower x error
            0.0,                  # Upper x error
            float(err_plot[i]),   # Lower y error
            float(err_plot[i])    # Upper y error
        )

# Create the central scale-factor curve
    sf_graph = ROOT.TGraph(n)

    for i in range(n):
        sf_graph.SetPoint(i, float(x_plot[i]), float(sf_plot[i]))

# Configure the uncertainty band
    sf_band.SetTitle(
        "Trigger scale factor;Trijet Mass [GeV];Scale factor"
    )
    sf_band.SetFillColorAlpha(ROOT.kAzure - 9, 0.45)
    sf_band.SetLineColor(ROOT.kAzure - 9)
    sf_band.SetMarkerSize(0)

# Configure the central curve
    sf_graph.SetLineColor(ROOT.kBlue + 2)
    sf_graph.SetLineWidth(3)
    sf_graph.SetMarkerSize(0)

# Create canvas
    canvas = ROOT.TCanvas("canvas_sf", "Trigger scale factor", 800, 600)

# Draw the band first, then the central curve
    sf_band.Draw("A3")
    sf_band.GetXaxis().SetLimits(float(xmin), float(xmax))
    sf_band.GetYaxis().SetTitle("Scale factor")

    sf_graph.Draw("L SAME")

# Legend
    legend = ROOT.TLegend(0.55, 0.75, 0.88, 0.88)
    legend.AddEntry(sf_graph, "Scale factor", "l")
    legend.AddEntry(sf_band, "1#sigma uncertainty", "f")
    legend.Draw()

    canvas.SetGrid()
    canvas.Modified()
    canvas.Update()

# Save plot
    filename = f"Trigger_scale_factor_{ch}{binomialsuffix}"
    canvas.SaveAs(f"{folder}/{filename}.pdf")
    canvas.SaveAs(f"{folder}/{filename}.png")


###########################################################################################################

def plot_data_and_MC_trigger_efficiency(fit_data_func, fit_sim_func, folder, ch, binomialsuffix):

# fit_data_func is fitted function describing the trigger efficiency for data (SingleMuon)
# fit_sim_func is fitted function describing the trigger efficiency for simulation (QCDPlusTTbar)
# folder is a folder where scale factor plot will be saved
# ch is channel, i.e., boosted or semiboosted
# binomialsuffix is a suffix to file names if QCD+TTbar dataset is treated with binomial statistics (if program is called with -dB argument)

    fit_data_func.SetLineColor(ROOT.kRed)
    fit_sim_func.SetLineColor(ROOT.kBlue)

    fit_data_func.SetRange(0, 6000)
    fit_sim_func.SetRange(0, 6000)

# Create a canvas
    c = ROOT.TCanvas("c", "Fit functions comparison", 800, 600)
    fit_data_func.SetTitle("SingleMuon and QCD+TTbar trigger efficiency functions;Trijet Mass [GeV];Trigger efficiency")
    fit_data_func.SetMinimum(0)
    fit_data_func.SetMaximum(1.1)

# Draw both functions
    fit_data_func.Draw()
    fit_sim_func.Draw("SAME")

    c.Update()

# Create a legend
    legend = ROOT.TLegend(0.60, 0.75, 0.88, 0.60)
    legend.AddEntry(fit_data_func, "SingleMuon Fit", "l")
    legend.AddEntry(fit_sim_func, "QCD+TTbar Fit", "l")
    legend.Draw()

    ltx = ROOT.TLatex()
    ltx.SetNDC()
    ltx.SetTextFont(62)
    ltx.SetTextSize(0.04)
    ltx.SetTextAlign(10)
    x_desc = ROOT.gStyle.GetPadLeftMargin()+0.03
    y_desc = 1.0 - ROOT.gStyle.GetPadTopMargin()
    if ch == "semiboosted":
        title = "Semiboosted"
    elif ch == "boosted":
        title = "Boosted"

    ltx.DrawLatex(x_desc, y_desc, title)

    c.SetGrid()
    c.Modified()
    c.Update()

 # Save plot
    filename = f"SingleMuon_vs_QCDTTbar_{ch}_plot{binomialsuffix}"
    c.SaveAs(f"{folder}/{filename}.pdf")
    c.SaveAs(f"{folder}/{filename}.png")






if __name__ == "__main__":
    ROOT.gROOT.SetBatch(True)

    parser = ArgumentParser(description="Do -h to see usage")
    parser.add_argument('-d', '--directory', help='Directory where subfolders with input files are stored and where output files will be saved', default="")
    parser.add_argument('-y', '--year', help='Data taking year (default: %(default)s)', default="2017_2018")
    parser.add_argument('-dB', dest="divideHistosBinomial", action='store_true', help="Use QCD+TTbar histograms with binomial statistics(default: %(default)s)", default=False)

    args = parser.parse_args()
    directory = args.directory
    year = args.year

    datasetFolderList = ["JetHT_TriggerEff", "trigBias_SingleMuon", "trigBias_NormalizedQCDPlusTTbar"]

    hnames = ["j3_SR_VR_Joined_passFailJoined_boosted_nominal", "j3_SR_VR_Joined_passFailJoined_semiboosted_nominal"]

    fit_objects = {}

    binomialSuffix = ""
    if (args.divideHistosBinomial == True):
        binomialSuffix = binomialSuffix + "_binomial_errors"

    for datasetFolder in datasetFolderList:
        if ("QCD" in datasetFolder) and (args.divideHistosBinomial == True):     # if QCD+TTbar dataset is treated with binomial statistics
            filepath = f"{directory}/{datasetFolder}/TeffHistos_binomial_errors.root"
        else:
            filepath = f"{directory}/{datasetFolder}/TeffHistos.root"
        for hname in hnames:
            if ("JetHT" in filepath) or ("SingleMuon" in filepath):
                hname = hname + '_clone'
            try:
                fit_func, fit_result = fit_trigger_efficiency(filepath, hname, binomialSuffix)
            except Exception as e:
                print(f"Execution Failed: {e}")

# Trigger scale factor is calculated using SingleMuon and QCD+TTbar data
            if "JetHT" in datasetFolder:
                continue
            if "SingleMuon" in datasetFolder:
                key_func = key_result = "SingleMuon_"
            if "QCD" in datasetFolder:
                key_func = key_result = "QCDPlusTTbar_"
            if "semiboosted" in hname:
                key_func = key_func + "semiboosted_fit_function"
                key_result = key_result + "semiboosted_fit_result"
            elif "boosted" in hname:
                key_func = key_func + "boosted_fit_function"
                key_result = key_result + "boosted_fit_result"
            fit_objects[key_func] = fit_func
            fit_objects[key_result] = fit_result

#-----------------------------------------------------------------------------------------
#    Calculation and plotting of the trigger scale factor and confidence interval
#-----------------------------------------------------------------------------------------
    for channel in ["boosted", "semiboosted"]:
        fit_result_data = fit_objects[f"SingleMuon_{channel}_fit_result"]
        fit_func_data = fit_objects[f"SingleMuon_{channel}_fit_function"]
        fit_result_sim = fit_objects[f"QCDPlusTTbar_{channel}_fit_result"]
        fit_func_sim = fit_objects[f"QCDPlusTTbar_{channel}_fit_function"]
        try:
            sf_curve_and_uncertainty(fit_result_data, fit_func_data, fit_result_sim, fit_func_sim, directory, channel, binomialSuffix)
        except Exception as e:
            print(f"Execution Failed in the scale factor calculation part: {e}")

#     Plotting trigger efficiency fit functions for SingleMuon and QCD+TTbar on the same sf_graph
        try:
            plot_data_and_MC_trigger_efficiency(fit_func_data, fit_func_sim, directory, channel, binomialSuffix)
        except Exception as e:
            print(f"Execution Failed in the plotting data and MC efficiency functions: {e}")


