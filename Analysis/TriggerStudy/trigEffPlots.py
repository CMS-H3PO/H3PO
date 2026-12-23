import ROOT as r
from argparse import ArgumentParser
import os
from sys import exit

def drawDivided(hPass,hTot,label,outputFile="", rebinning = 1, divideSuffix=""):
    print ("----->>>> drawDivided: ", len(hPass))

    r.gStyle.SetPadRightMargin(0.01);
    r.gStyle.SetPadLeftMargin(0.095);
    
    n_cols = int(len(hPass)/2)

    c = r.TCanvas("c", "c", n_cols*400, 400)
    c.Divide(n_cols,1)    

    np = 0
    eff = []

    for name in hPass:    
        hp=hPass[name]
        ht=hTot[name]
        if hp.GetNbinsY() != 1:
            continue
        h1 = hPass[name].Clone()
        h1.SetDirectory(0)
        h2 = hTot[name].Clone()
        h2.SetDirectory(0)

        if rebinning != 1:
            h1.Rebin(rebinning)
            h2.Rebin(rebinning)

        if ("binomial" in divideSuffix): #divide histograms assuming binomial statistics).
            h1.Divide(h1,h2,1.,1.,"B")
        else:
            h1.Divide(h2)
        eff.append(h1)

        np+=1
        c.cd(np)
        c.SetGrid()

        eff[-1].SetMinimum(0)
        eff[-1].SetMaximum(1.1)
        eff[-1].SetStats(0)
        eff[-1].Draw()
        r.gPad.SetGrid()
        r.gPad.Update()
        
    c.SaveAs(outputFile)
    return eff

def drawEfficiency(hPass,hTot,label,outputFile="", rebinning = 1, divideSuffix=""):
    print ("----->>>> drawEfficiency: ", len(hPass))
    r.gStyle.SetPadRightMargin(0.095);
    r.gStyle.SetPadLeftMargin(0.075);

    n_cols = int(len(hPass)/2)
    c = r.TCanvas("c", "c", n_cols*400, 800)
    c.Divide(n_cols,2)

    np = 0
    eff = []
    painted = []

    for name in hPass:        
        hp=hPass[name]
        ht=hTot[name]

        if hp.GetNbinsY() == 1 and rebinning != 1:
            hp.Rebin(rebinning)
            ht.Rebin(rebinning)
            
        eff_tmp = r.TEfficiency(hp,ht)
        eff.append(eff_tmp)

        np+=1
        c.cd(np)
        c.SetGrid()
        
        if hp.GetNbinsY() == 1:
            eff[-1].SetLineWidth(1)
            eff[-1].Draw("A")

            r.gPad.Update()

            graph = eff[-1].GetPaintedGraph()
            graph.SetMaximum(1.1)
            graph.SetMinimum(0)
            painted.append(graph)

            r.gPad.SetGrid()
            r.gPad.Update()
        else:
            eff[-1].Paint("zcol")
            histogram = eff[-1].GetPaintedHistogram()
            histogram.SetMaximum(1)
            histogram.SetMinimum(0)
            histogram.Draw("zcol")
            painted.append(histogram)
            
    c.cd(1)

    ltx = r.TLatex()
    ltx.SetTextFont(62)
    ltx.SetTextColor(1)
    ltx.SetTextSize(0.06)
    ltx.SetTextAlign(21)
    ltx.DrawTextNDC(0.55, 0.95, label)

    c.SaveAs(outputFile)

    return eff
    
def readInHistos(infile, histoList, ext):
    histos = {}
    f = r.TFile.Open(infile)
    for name in histoList:
        hname = name
        if ext != '':
            hname += ext
        histos[name] = f.Get(hname)
        histos[name].SetDirectory(0)
    f.Close()
    return histos


def joinPassFailRegions(histo_map):
    joined = {}
    for name, h in histo_map.items():
        if 'pass' in name:            
            fail_name = name.replace('pass', 'fail')
            name_join = name.replace('pass', 'passFailJoined')            
            h_join = h.Clone(name_join)
            h_fail = histo_map[fail_name]
            h_join.Add(h_fail)
            title_join = h.GetXaxis().GetTitle().replace('Pass', 'PassFailJoined')
            h_join.GetXaxis().SetTitle(title_join)
            joined[name_join] = h_join
    return joined

def join_SR_VR_Regions(histo_map):
    joined = {}
    for name, h in histo_map.items():
        if 'SR' in name:
            VR_name = name.replace('SR', 'VR')
            name_join = name.replace('SR', 'SR_VR_Joined')
            h_join = h.Clone(name_join)
            h_VR = histo_map[VR_name]
            h_join.Add(h_VR)
            title_join = h.GetXaxis().GetTitle().replace('Signal', 'Signal Validation')
            h_join.GetXaxis().SetTitle(title_join)
            joined[name_join] = h_join
    return joined

if __name__ == "__main__":
    """
    histoList_boosted = ['j3_SR_pass_boosted',
                         'j3_VR_pass_boosted',
                         'j3_SR_fail_boosted',
                        'j3_VR_fail_boosted',
                         'mjj_vs_mjjj_SR_pass_boosted',
                         'mjj_vs_mjjj_VR_pass_boosted',
                         'mjj_vs_mjjj_SR_fail_boosted',
                         'mjj_vs_mjjj_VR_fail_boosted'
                         ]
    
    histoList_semiboosted = ['j3_SR_pass_semiboosted',
                             'j3_VR_pass_semiboosted',
                             'j3_SR_fail_semiboosted',
                             'j3_VR_fail_semiboosted',
                             'mjj_vs_mjjj_SR_fail_semiboosted',
                             'mjj_vs_mjjj_SR_pass_semiboosted',
                             'mjj_vs_mjjj_VR_pass_semiboosted',
                             'mjj_vs_mjjj_VR_fail_semiboosted',
                             ]
    """
    histoList_boosted = ['j3_SR_pass_boosted_nominal',
                         'j3_VR_pass_boosted_nominal',
                         'j3_SR_fail_boosted_nominal',
                         'j3_VR_fail_boosted_nominal',
                         'mjj_vs_mjjj_SR_pass_boosted_nominal',
                         'mjj_vs_mjjj_VR_pass_boosted_nominal',
                         'mjj_vs_mjjj_SR_fail_boosted_nominal',
                         'mjj_vs_mjjj_VR_fail_boosted_nominal'
                         ]
    
    histoList_semiboosted = ['j3_SR_pass_semiboosted_nominal',
                             'j3_VR_pass_semiboosted_nominal',
                             'j3_SR_fail_semiboosted_nominal',
                             'j3_VR_fail_semiboosted_nominal',
                             'mjj_vs_mjjj_SR_fail_semiboosted_nominal',
                             'mjj_vs_mjjj_SR_pass_semiboosted_nominal',
                             'mjj_vs_mjjj_VR_pass_semiboosted_nominal',
                             'mjj_vs_mjjj_VR_fail_semiboosted_nominal',
                             ]
    r.gROOT.SetBatch(True)
    r.gStyle.SetPadTickX(1)
    r.gStyle.SetPadTickY(1)

    parser = ArgumentParser(description="Do -h to see usage")
    parser.add_argument('-t', '--trigger', help='ROOT file for the trigger', default="")
    parser.add_argument('-r', '--refTrigger', help='ROOT file for the reference trigger', default="")
    parser.add_argument('-o', '--outdir', help='Output directory', default="tmp")
    parser.add_argument('-l', '--label', help='Label', default="")
    parser.add_argument('-b', '--binning', help='Rebinning', default="1")
    parser.add_argument('-d', dest="divideHistos", action='store_true',
                        help="Divide Histograms (do not use TEfficiency)(default: %(default)s)",
                        default=False)
    parser.add_argument('-dB', dest="divideHistosBinomial", action='store_true',
                        help="Divide Histograms using 'B'(binomial) option(default: %(default)s)",
                        default=False)
    
    args = parser.parse_args()
    nbinsForRebinning = int(args.binning)

    if (args.divideHistos == True) and (args.divideHistosBinomial == True):
        print ("Both -d and -dB options are used. Only one or none of them can be used")
        exit(0)

    if (args.divideHistos == False) and (args.divideHistosBinomial == False):
        func = drawEfficiency
        print ("Drawing real eff histos")
    else:
        func = drawDivided
        if (args.divideHistosBinomial == False):
            print ("Drawing divided histos")
        else:
            print ("Drawing divided histos using 'B' (binomial) option")
    fname = args.trigger if args.trigger != "" else args.refTrigger
    if fname == "":
        print ("Input file not specified. Exiting...")
        exit(1)
        
    if args.trigger == "":
        hext_ref = ""
        hext_trig = "_refTrig"
    else:
        hext_ref = "_refTrig"
        hext_trig = "_refAndAnTrig"


    print ("hext_ref = ", hext_ref, "hext_trig = ", hext_trig)
    if not os.path.exists(args.outdir):
        try:
            os.makedirs(args.outdir)
        except OSError:
            if not os.path.isdir(args.outdir):
                raise
            
    # --- Draw boosted
    ref_histos_b = readInHistos(fname, histoList_boosted, hext_ref)
    trig_histos_b = readInHistos(fname, histoList_boosted, hext_trig)
    ref_histosJoined_b = joinPassFailRegions(ref_histos_b)
    trig_histosJoined_b = joinPassFailRegions(trig_histos_b)
    ref_SR_VR_histosJoined_b = join_SR_VR_Regions(ref_histosJoined_b)
    trig_SR_VR_histosJoined_b = join_SR_VR_Regions(trig_histosJoined_b)

    # print ("ref histoname =  ", ref_histos_b['j3_SR_pass_boosted'])
    # print ("trig histoname = ", trig_histos_b['j3_SR_pass_boosted'])
    divideSuffix = ""
    if (args.divideHistosBinomial == True):
        divideSuffix = divideSuffix + "_binomial_errors"
            
    outfile = "{0}/boosted_{1}_rebin_{2}{3}.pdf".format(args.outdir, args.label, nbinsForRebinning, divideSuffix)
    histo_label = args.label + ', B'

    eff_b =  func(trig_histos_b, ref_histos_b, histo_label, outfile, nbinsForRebinning, divideSuffix)
    
    #----------------------
    
    
    outfile = "{0}/boostedJoined_{1}_rebin_{2}{3}.pdf".format(args.outdir, args.label, nbinsForRebinning, divideSuffix)
    histo_label = args.label + ', B'
    effJoined_b = func(trig_histosJoined_b, ref_histosJoined_b, histo_label, outfile, nbinsForRebinning, divideSuffix)

    outfile = "{0}/SR_VR_boostedJoined_{1}_rebin_{2}{3}.pdf".format(args.outdir, args.label, nbinsForRebinning, divideSuffix)
    histo_label = args.label + ', B'
    effSR_VR_Joined_b = func(trig_SR_VR_histosJoined_b, ref_SR_VR_histosJoined_b, histo_label, outfile, nbinsForRebinning, divideSuffix)



    # --- Draw semiboosted
    ref_histos_sb = readInHistos(fname, histoList_semiboosted, hext_ref)
    trig_histos_sb = readInHistos(fname, histoList_semiboosted, hext_trig)    
    ref_histosJoined_sb = joinPassFailRegions(ref_histos_sb)
    trig_histosJoined_sb = joinPassFailRegions(trig_histos_sb)
    ref_SR_VR_histosJoined_sb = join_SR_VR_Regions(ref_histosJoined_sb)
    trig_SR_VR_histosJoined_sb = join_SR_VR_Regions(trig_histosJoined_sb)


    outfile = "{0}/semiboosted_{1}_rebin_{2}{3}.pdf".format(args.outdir, args.label, nbinsForRebinning, divideSuffix)
    histo_label = args.label + ', SB'
    eff_sb = func(trig_histos_sb, ref_histos_sb, histo_label, outfile, nbinsForRebinning, divideSuffix)

    outfile = "{0}/semiboostedJoined_{1}_rebin_{2}{3}.pdf".format(args.outdir, args.label, nbinsForRebinning, divideSuffix)
    histo_label = args.label + ', SB'
    effJoined_sb = func(trig_histosJoined_sb, ref_histosJoined_sb, histo_label, outfile, nbinsForRebinning, divideSuffix)

    outfile = "{0}/SR_VR_semiboostedJoined_{1}_rebin_{2}{3}.pdf".format(args.outdir, args.label, nbinsForRebinning, divideSuffix)
    histo_label = args.label + ', SB'
    effSR_VR_Joined_sb = func(trig_SR_VR_histosJoined_sb, ref_SR_VR_histosJoined_sb, histo_label, outfile, nbinsForRebinning, divideSuffix)



    
    root_outfile = "{0}/TeffHistos{1}.root".format(args.outdir, divideSuffix)
    root_ofp = r.TFile(root_outfile, 'RECREATE')
    for p in eff_b:        
        p.Write()
    for p in effJoined_b:        
        p.Write()
    for p in effSR_VR_Joined_b:
        p.Write()
    for p in eff_sb:        
        p.Write()
    for p in effJoined_sb:        
        p.Write()
    for p in effSR_VR_Joined_sb:
        p.Write()
 
    root_ofp.Close()

    
