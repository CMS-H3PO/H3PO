"""
Plot signal selection efficiencies for X->YH->6b mass points.

Modelled on HHH_2DAlphabet/tools/plotLimits.py, but for selection efficiencies
read from cut-flow histograms instead of limits. Every input file is opened only
once and the efficiencies for all requested selections (boosted, semiboosted)
and categories (Pass, Fail) are extracted in that single pass. One plot is then
produced per (selection, category) combination.

Modes:
  * 2D efficiency map vs (mX, mY)           : one input folder
  * 2D ratio map (input2 / input1)          : two input folders
  * 1D efficiency vs mY (fixed mX) or vs mX
    (fixed mY), one curve per input folder  : --mX or --mY
  * 1D ratios to the first input            : --mX/--mY together with --ratio

By default the numerator is the cut-flow bin labelled with the category name.
With --fit-region it is instead the integral of the 2D mjj_vs_mjjj histogram
used in the limit-setting fits, over 1000 < mjjj < 4500 GeV and
200 < mjj < 4500 GeV (configurable with --fitXmin/--fitXmax/--fitYmin/--fitYmax).
The denominator is always the total count in the first cut-flow bin.

Examples:
  python plotEfficiency.py -i /STORE/HHH/Histograms/Run2/latest --fit-region
  python plotEfficiency.py -i /STORE/HHH/Histograms/Run2/latest --fit-region --fitXmin 1200 --fitYmin 300
  python plotEfficiency.py -i /STORE/HHH/Histograms/Run2/latest
  python plotEfficiency.py -i old/ new/ -l Old New
  python plotEfficiency.py -i old/ new/ -l Old New --mX 2000 --ratio


Credits: Claude AI
"""

import argparse
import glob
import os
import re
import sys
from pathlib import Path

import ROOT

try:
    from TwoDAlphabet.ext import CMS_lumi
except ImportError:
    CMS_lumi = None


SAMPLE_PREFIX = 'XToYHTo6B'
FILE_PATTERN = re.compile(SAMPLE_PREFIX + r'_MX-(\d+)_MY-(\d+)_Histograms\.root$')

# Default z-axis maximum per category for 2D efficiency maps (as in the original script)
DEFAULT_MAX_Z = {'Pass': 0.30, 'Fail': 0.005}
DEFAULT_RATIO_RANGE = (0.85, 1.15)


# ---------------------------------------------------------------------------
# Data collection
# ---------------------------------------------------------------------------

def findSamples(inputDir):
    """Return a sorted list of (mX, mY, file_path) found in inputDir."""
    samples = []
    for file_path in glob.glob(os.path.join(inputDir, SAMPLE_PREFIX + '_MX-*_MY-*_Histograms.root')):
        m = FILE_PATTERN.search(os.path.basename(file_path))
        if m:
            samples.append((int(m.group(1)), int(m.group(2)), file_path))
    return sorted(samples)


def getBinByLabel(hist, label):
    axis = hist.GetXaxis()
    for b in range(1, axis.GetNbins() + 1):
        if axis.GetBinLabel(b) == label:
            return b
    return -1


def getIntegralBinRange(axis, lo, hi, axisName, hname, warned):
    """
    Return the (first, last) bins covering [lo, hi]. Small offsets keep a value
    sitting exactly on a bin edge from pulling in the neighbouring bin. Warns
    (once per histogram/axis) if the range does not fall on bin edges, since only
    whole bins are integrated.
    """
    eps = 1e-6 * (axis.GetXmax() - axis.GetXmin())
    first = axis.FindBin(lo + eps)
    last = axis.FindBin(hi - eps)
    low_edge = axis.GetBinLowEdge(first)
    up_edge = axis.GetBinUpEdge(last)
    key = (hname, axisName)
    if key not in warned and (abs(low_edge - lo) > eps or abs(up_edge - hi) > eps):
        print("WARNING: Requested {0} range [{1}, {2}] in {3} does not fall on bin edges; "
              "integrating whole bins over [{4}, {5}]".format(axisName, lo, hi, hname, low_edge, up_edge))
        warned.add(key)
    return first, last


def getFitRegionCount(f, region, sel, step, syst, fitRange, warned):
    """
    Numerator count from the 2D mjj_vs_mjjj histogram used in the fits, integrated
    over fitRange = (xmin, xmax, ymin, ymax) with x = mjjj and y = mjj.
    Returns None if the histogram is missing.
    """
    hname = 'mjj_vs_mjjj_{0}_{1}_{2}_{3}'.format(region, step.lower(), sel, syst)
    h = f.Get(hname)
    if not h:
        return None, hname
    xmin, xmax, ymin, ymax = fitRange
    bx1, bx2 = getIntegralBinRange(h.GetXaxis(), xmin, xmax, 'x', hname, warned)
    by1, by2 = getIntegralBinRange(h.GetYaxis(), ymin, ymax, 'y', hname, warned)
    return h.Integral(bx1, bx2, by1, by2)/3., hname


def getEfficiencies(inputDir, categories, region, syst, m_X=None, m_Y=None, fitRange=None):
    """
    Open each signal file in inputDir once and extract the efficiency for every
    (selection, step) in categories.

    The denominator is always the total count from the first bin of the cut-flow
    histogram. The numerator is either the cut-flow bin labelled with the step or,
    if fitRange is given, the integral of the corresponding mjj_vs_mjjj histogram
    over the fit region.

    Returns {(selection, step): {(mX, mY): efficiency}}.
    """
    warned = set()
    effs = {cat: {} for cat in categories}
    selections = sorted(set(sel for sel, _ in categories))

    samples = findSamples(inputDir)
    if not samples:
        print("WARNING: No signal files found in {0}".format(inputDir))

    for (mX, mY, file_path) in samples:
        if m_X is not None and mX != m_X:
            continue
        if m_Y is not None and mY != m_Y:
            continue

        f = ROOT.TFile.Open(file_path)
        if not f or f.IsZombie():
            print("WARNING: Could not open {0}, skipping".format(file_path))
            continue

        for sel in selections:
            hname = 'cutFlowHisto_{0}_{1}_{2}'.format(region, sel, syst)
            cf = f.Get(hname)
            if not cf:
                print("WARNING: {0} not found in {1}, skipping".format(hname, file_path))
                continue

            totalCount = cf.GetBinContent(1)
            if totalCount <= 0.:
                print("WARNING: Zero total count in {0} for (mX, mY) = ({1}, {2}), skipping".format(hname, mX, mY))
                continue

            for (s, step) in categories:
                if s != sel:
                    continue
                if fitRange is not None:
                    passCount, h2name = getFitRegionCount(f, region, sel, step, syst, fitRange, warned)
                    if passCount is None:
                        print("WARNING: {0} not found in {1}, skipping".format(h2name, file_path))
                        continue
                else:
                    bin_step = getBinByLabel(cf, step)
                    if bin_step < 0:
                        print("WARNING: Bin '{0}' not found in {1} in {2}, skipping".format(step, hname, file_path))
                        continue
                    passCount = cf.GetBinContent(bin_step)
                effs[(sel, step)][(mX, mY)] = passCount / totalCount

        f.Close()

    return effs


def getRatios(num, den):
    ratios = {}
    for key in num:
        if key not in den:
            print("WARNING: Mass point {0} missing from the denominator input, skipping".format(key))
            continue
        if den[key] == 0.:
            print("WARNING: Zero denominator efficiency for mass point {0}, skipping".format(key))
            continue
        ratios[key] = num[key] / den[key]
    return ratios


# ---------------------------------------------------------------------------
# Graph helpers
# ---------------------------------------------------------------------------

def make1DGraph(values, m_X):
    # if mX is fixed, plot vs mY; otherwise vs mX
    idx = 1 if m_X is not None else 0
    points = sorted((key[idx], val) for key, val in values.items())
    graph = ROOT.TGraph()
    for n, (x, y) in enumerate(points):
        graph.SetPoint(n, x, y)
    return graph


def make2DGraph(values):
    graph = ROOT.TGraph2D()
    for n, ((mX, mY), val) in enumerate(sorted(values.items())):
        graph.SetPoint(n, mX, mY, val)
    return graph


def getLegendLabels(legends, inputs, ratio):
    defaults = [os.path.basename(os.path.normpath(i)) for i in inputs]
    labels = legends if (legends and len(legends) == len(inputs)) else None

    if ratio:
        if legends and len(legends) == len(inputs) - 1:
            return legends
        base = labels if labels else defaults
        return ["{0} / {1}".format(base[i], base[0]) for i in range(1, len(inputs))]

    return labels if labels else defaults


def categoryLabel(selection, step, fitRegion):
    label = "{0}, {1}".format(selection, step)
    if fitRegion:
        label += ", fit region"
    return label


def categoryTag(selection, step, fitRegion):
    tag = '{0}_{1}'.format(selection, step)
    if fitRegion:
        tag += '_fitRegion'
    return tag


def drawCMSLabel(c, extraText):
    if CMS_lumi is not None:
        CMS_lumi.extraText = extraText
        CMS_lumi.writeExtraText = bool(extraText)
        CMS_lumi.lumi_sqrtS = "13 TeV"
        CMS_lumi.cmsTextSize = 0.4
        CMS_lumi.lumiTextSize = 0.4
        CMS_lumi.cmsTextOffset = 0.2
        CMS_lumi.CMS_lumi(c, 0, 11)
    else:
        # simple fallback when TwoDAlphabet is not available
        latex = ROOT.TLatex()
        latex.SetNDC()
        latex.SetTextAlign(11)
        latex.SetTextFont(61)
        latex.SetTextSize(0.045)
        x = c.GetLeftMargin()
        y = 1. - c.GetTopMargin() + 0.01
        latex.DrawLatex(x, y, "CMS")
        if extraText:
            latex.SetTextFont(52)
            latex.SetTextSize(0.035)
            latex.DrawLatex(x + 0.09, y, extraText)
        latex.SetTextFont(42)
        latex.SetTextAlign(31)
        latex.SetTextSize(0.035)
        latex.DrawLatex(1. - c.GetRightMargin(), y, "13 TeV")


def saveCanvas(c, output, tag, extensions):
    stem = Path(output)
    stem = stem.with_name(stem.name[:-len(stem.suffix)] if stem.suffix else stem.name)
    for ext in extensions:
        if not ext.startswith('.'):
            ext = '.' + ext
        c.SaveAs('{0}_{1}{2}'.format(stem, tag, ext))


# ---------------------------------------------------------------------------
# Plotting
# ---------------------------------------------------------------------------

def make2DPlot(effs, selection, step, labels, logZ, minZ, maxZ, extraText, output, extensions, fitRegion=False):
    cat = categoryLabel(selection, step, fitRegion)
    effLabel = "Selection efficiency ({0})".format(cat)
    tag = categoryTag(selection, step, fitRegion)

    if len(effs) == 1:
        values = effs[0]
        if not values:
            print("WARNING: No points for {0}, {1}; skipping plot".format(selection, step))
            return
        zTitle = effLabel
        zmin = 0. if minZ is None else minZ
        zmax = DEFAULT_MAX_Z.get(step) if maxZ is None else maxZ
        if logZ and zmin <= 0.:
            zmin = 0.1 * min(v for v in values.values() if v > 0.) if any(v > 0. for v in values.values()) else 1e-6
    else:
        values = getRatios(effs[1], effs[0])
        if not values:
            print("WARNING: No common points for {0}, {1}; skipping ratio plot".format(selection, step))
            return
        zTitle = "Ratio of selection efficiencies ({0})".format(cat)
        if labels and len(labels) == 2:
            zTitle += " ({1} / {0})".format(*labels)
        zmin = DEFAULT_RATIO_RANGE[0] if minZ is None else minZ
        zmax = DEFAULT_RATIO_RANGE[1] if maxZ is None else maxZ
        tag += '_ratio'

    maxVal = max(values.values())
    maxKey = max(values, key=values.get)
    print("{0}, {1}: maximum {2} = {3:.5g} at (mX, mY) = {4}".format(
        selection, step, 'ratio' if len(effs) > 1 else 'efficiency', maxVal, maxKey))

    minVal = min(values.values())
    minKey = min(values, key=values.get)
    print("{0}, {1}: minimum {2} = {3:.5g} at (mX, mY) = {4}".format(
        selection, step, 'ratio' if len(effs) > 1 else 'efficiency', minVal, minKey))

    graph = make2DGraph(values)
    graph.SetTitle(";m_{X} [GeV];m_{Y} [GeV];" + zTitle)

    c = ROOT.TCanvas("c_{0}".format(tag), "", 1000, 900)
    c.cd()

    if zmin is not None:
        graph.SetMinimum(zmin)
    if zmax is not None:
        graph.SetMaximum(zmax)

    graph.Draw("cont4z")
    c.SetLogz(logZ)

    drawCMSLabel(c, extraText)
    c.Update()
    saveCanvas(c, output, tag, extensions)
    c.Close()


def make1DPlot(effs, selection, step, labels, m_X, m_Y, ratio, logY, minY, maxY, extraText, output, extensions, fitRegion=False):
    cat = categoryLabel(selection, step, fitRegion)
    effLabel = "Selection efficiency ({0})".format(cat)
    tag = categoryTag(selection, step, fitRegion)
    tag += '_mX-{0}'.format(m_X) if m_X is not None else '_mY-{0}'.format(m_Y)

    if ratio:
        curves = [getRatios(e, effs[0]) for e in effs[1:]]
        yTitle = "Ratio of selection efficiencies ({0})".format(cat)
        tag += '_ratio'
    else:
        curves = effs
        yTitle = effLabel

    xTitle = "m_{Y} [GeV]" if m_X is not None else "m_{X} [GeV]"
    fixed = "m_{{X}} = {0} GeV".format(m_X) if m_X is not None else "m_{{Y}} = {0} GeV".format(m_Y)

    c = ROOT.TCanvas("c_{0}".format(tag), "", 1000, 900)
    c.cd()
    c.SetGrid()

    mg = ROOT.TMultiGraph()
    mg.SetTitle(";{0};{1}".format(xTitle, yTitle))
    legend = ROOT.TLegend(0.50, 0.88 - 0.05 * (len(curves) + 1), 0.83, 0.88)
    legend.SetBorderSize(0)
    legend.SetFillStyle(0)
    legend.SetHeader(fixed)

    colors = [ROOT.kBlack, ROOT.kRed + 1, ROOT.kBlue + 1, ROOT.kGreen + 2,
              ROOT.kMagenta + 1, ROOT.kOrange + 7, ROOT.kCyan + 2, ROOT.kViolet - 3]
    graphs = []
    for i, values in enumerate(curves):
        if not values:
            print("WARNING: No points for curve '{0}' ({1}, {2}); skipping curve".format(labels[i], selection, step))
            continue
        g = make1DGraph(values, m_X)
        g.SetLineStyle(i % 10 + 1)
        g.SetLineWidth(2)
        g.SetLineColor(colors[i % len(colors)])
        g.SetMarkerColor(colors[i % len(colors)])
        g.SetMarkerStyle(20 + i % 14)
        mg.Add(g)
        legend.AddEntry(g, labels[i], "lp")
        graphs.append(g)

    if not graphs:
        print("WARNING: No curves with points for {0}, {1}; skipping plot".format(selection, step))
        c.Close()
        return

    mg.Draw("ALP")
    if minY is not None:
        mg.SetMinimum(minY)
    elif not logY and not ratio:
        mg.SetMinimum(0.)
    if maxY is not None:
        mg.SetMaximum(maxY)
    c.SetLogy(logY)

    legend.Draw()
    drawCMSLabel(c, extraText)
    c.Update()
    saveCanvas(c, output, tag, extensions)
    c.Close()


def makePlots(args):
    m_X, m_Y = args.mX, args.mY
    plot1D = m_X is not None or m_Y is not None

    if not plot1D and len(args.input) > 2:
        print("ERROR: 2D plots accept one input (efficiency map) or two inputs (ratio map)")
        sys.exit(1)
    if args.ratio and len(args.input) < 2:
        print("ERROR: --ratio requires at least two inputs")
        sys.exit(1)

    categories = [(sel, step) for sel in args.selections for step in args.steps]

    fitRange = None
    if args.fit_region:
        fitRange = (args.fitXmin, args.fitXmax, args.fitYmin, args.fitYmax)
        print("Numerator counts from mjj_vs_mjjj_{0}_<pass|fail>_<selection>_{1} integrated over "
              "{2} < mjjj < {3} GeV, {4} < mjj < {5} GeV".format(args.region, args.syst, *fitRange))

    # single pass over the files of each input: all categories collected at once
    allEffs = []
    for inputDir in args.input:
        print("\nProcessing {0}...".format(inputDir))
        effs = getEfficiencies(inputDir, categories, args.region, args.syst, m_X, m_Y, fitRange)
        if not any(effs.values()):
            print("ERROR: No efficiency points found in {0}".format(inputDir))
            sys.exit(1)
        allEffs.append(effs)

    if args.verbose:
        for inputDir, effs in zip(args.input, allEffs):
            for cat in categories:
                for key, val in sorted(effs[cat].items()):
                    print("{0} {1} {2}: eff = {3:.5g}".format(inputDir, cat, key, val))

    ratio = args.ratio or (not plot1D and len(args.input) == 2)
    labels = getLegendLabels(args.legend, args.input, args.ratio if plot1D else False)

    print("")
    for (sel, step) in categories:
        effs = [e[(sel, step)] for e in allEffs]
        if plot1D:
            make1DPlot(effs, sel, step, labels, m_X, m_Y, args.ratio, args.logY,
                       args.minY, args.maxY, args.extraText, args.output, args.ext, args.fit_region)
        else:
            make2DPlot(effs, sel, step, labels, args.logZ, args.minZ, args.maxZ,
                       args.extraText, args.output, args.ext, args.fit_region)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def setStyle():
    # to run in the batch mode (to prevent canvases from popping up)
    ROOT.gROOT.SetBatch()

    ROOT.gROOT.SetStyle("Plain")
    ROOT.gStyle.SetPalette(57)
    ROOT.gStyle.SetOptStat(0)
    ROOT.gStyle.SetOptTitle(0)

    ROOT.gStyle.SetPadTickX(1)
    ROOT.gStyle.SetPadTickY(1)

    ROOT.gStyle.SetPadTopMargin(0.1)
    ROOT.gStyle.SetPadBottomMargin(0.1)
    ROOT.gStyle.SetPadLeftMargin(0.12)
    ROOT.gStyle.SetPadRightMargin(0.16)

    ROOT.gStyle.SetTitleOffset(1.5, "Y")
    ROOT.gStyle.SetTitleOffset(1.25, "Z")

    ROOT.gStyle.SetTitleFont(42, "")
    ROOT.gStyle.SetTitleFont(42, "XYZ")
    ROOT.gStyle.SetLabelFont(42, "XYZ")
    ROOT.gStyle.SetTextFont(42)
    ROOT.gStyle.SetStatFont(42)
    ROOT.gROOT.ForceStyle()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description="Plot signal selection efficiencies (2D maps, 2D ratio maps, 1D curves and 1D ratios)",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)

    parser.add_argument("-i", "--input", dest="input", nargs='*', required=True, metavar="INPUT",
                        help="Input folder(s) containing the <sample>_Histograms.root files. "
                             "2D: one folder gives an efficiency map, two give a ratio map (second / first). "
                             "1D: one curve per folder")
    parser.add_argument("-o", "--output", dest="output", default="Signal_efficiency.pdf",
                        help="Output file name. '_<selection>_<category>[_mX-..|_mY-..][_ratio]' is appended to the stem")
    parser.add_argument("--selections", dest="selections", nargs='*', default=['boosted', 'semiboosted'],
                        help="Selections (channels) to plot")
    parser.add_argument("--steps", dest="steps", nargs='*', default=['Pass', 'Fail'],
                        help="Cut-flow bin labels (categories) to plot")
    parser.add_argument("--region", dest="region", default="SR",
                        help="Region in the cut-flow histogram name, cutFlowHisto_<region>_<selection>_<syst>")
    parser.add_argument("--syst", dest="syst", default="nominal",
                        help="Systematic variation in the cut-flow histogram name")
    parser.add_argument("--fit-region", dest="fit_region", action="store_true", default=False,
                        help="Compute the numerator counts as integrals of the 2D mjj_vs_mjjj_<region>_<pass|fail>_<selection>_<syst> "
                             "histograms used in the fits, over the range given by --fitXmin/--fitXmax (mjjj) and --fitYmin/--fitYmax (mjj), "
                             "instead of taking them from the cut-flow histogram")
    parser.add_argument("--fitXmin", dest="fitXmin", type=float, default=1000., help="Lower x (mjjj) integration limit in GeV for --fit-region")
    parser.add_argument("--fitXmax", dest="fitXmax", type=float, default=4500., help="Upper x (mjjj) integration limit in GeV for --fit-region")
    parser.add_argument("--fitYmin", dest="fitYmin", type=float, default=200., help="Lower y (mjj) integration limit in GeV for --fit-region")
    parser.add_argument("--fitYmax", dest="fitYmax", type=float, default=4500., help="Upper y (mjj) integration limit in GeV for --fit-region")
    parser.add_argument("--mX", dest="mX", type=int, default=None,
                        help="Fix mX and plot efficiency vs mY (1D)")
    parser.add_argument("--mY", dest="mY", type=int, default=None,
                        help="Fix mY and plot efficiency vs mX (1D)")
    parser.add_argument("--ratio", dest="ratio", action="store_true", default=False,
                        help="For 1D plots with N>1 inputs, plot N-1 ratios to the first input instead of N curves")
    parser.add_argument("-l", "--legend", dest="legend", nargs='*', default=None,
                        help="Legend labels (N for curves, or N-1 for 1D ratios). Defaults to the folder names")
    parser.add_argument("--logY", dest="logY", action="store_true", default=False,
                        help="Log scale on the y-axis (1D)")
    parser.add_argument("--minY", dest="minY", type=float, default=None, help="y-axis minimum (1D)")
    parser.add_argument("--maxY", dest="maxY", type=float, default=None, help="y-axis maximum (1D)")
    parser.add_argument("--logZ", dest="logZ", action=argparse.BooleanOptionalAction, default=False,
                        help="Log scale on the z-axis (2D)")
    parser.add_argument("--minZ", dest="minZ", type=float, default=None,
                        help="z-axis minimum (2D). Defaults: 0 for maps, {0} for ratios".format(DEFAULT_RATIO_RANGE[0]))
    parser.add_argument("--maxZ", dest="maxZ", type=float, default=None,
                        help="z-axis maximum (2D). Defaults: {0} for maps, {1} for ratios".format(
                            ', '.join('{0} ({1})'.format(v, k) for k, v in DEFAULT_MAX_Z.items()), DEFAULT_RATIO_RANGE[1]))
    parser.add_argument("--extraText", dest="extraText", default="Simulation",
                        help="Text drawn next to the CMS label (empty string to disable)")
    parser.add_argument("--ext", dest="ext", nargs='*', default=['.pdf', '.png'],
                        help="Output file formats")
    parser.add_argument("-v", "--verbose", dest="verbose", action="store_true", default=False,
                        help="Print every efficiency value")

    args = parser.parse_args()

    if args.mX is not None and args.mY is not None:
        parser.error("--mX and --mY cannot be used at the same time")
    if args.fitXmin >= args.fitXmax or args.fitYmin >= args.fitYmax:
        parser.error("Fit-region lower limits must be smaller than the upper limits")

    # make sure the suffix of the output name is among the output formats
    suffix = Path(args.output).suffix
    if suffix and suffix not in args.ext:
        args.ext.append(suffix)

    setStyle()
    makePlots(args)
