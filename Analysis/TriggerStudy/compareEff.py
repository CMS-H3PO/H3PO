import ROOT
import tdrstyle
import os
from argparse import ArgumentParser


def CMS_status(status, pos):
  title = ROOT.TLatex()
  title.SetTextSize(0.055)
  title.SetLineWidth(2)
  title.SetNDC()
  titleTxt="#scale[1.0]{#bf{CMS}}#scale[0.9]{#it{ "+ status+"}}"
  align = 11 if pos == 'left' else 31
  title.SetTextAlign(align)
  x = ROOT.gPad.GetLeftMargin() if pos == 'left' else 1-ROOT.gPad.GetRightMargin()
  y = 1-0.85*ROOT.gPad.GetTopMargin()  
  title.DrawLatex(x, y, titleTxt)
  title.SetTextSize(0.05)
  return title

def draw_title(title_txt, pos, factor):
    title = ROOT.TLatex()
    title.SetTextSize(0.055)
    title.SetTextFont(42)

    title.SetLineWidth(2)
    title.SetNDC()
    #titleTxt="#scale[1.0]{CMS}#scale[0.9]{#it{#bf{ "+ status+"}}}"
    align = 11 if pos == 'left' else 31
    title.SetTextAlign(align)
    # factor = 1.2
    x = factor*ROOT.gPad.GetLeftMargin() if pos == 'left' else 1-factor*ROOT.gPad.GetRightMargin()
    #y = 1-2.5*ROOT.gPad.GetTopMargin()
    y = 1-0.85*ROOT.gPad.GetTopMargin()

    title.DrawLatex(x, y, title_txt)
    title.SetTextSize(0.05)
    return title

parser = ArgumentParser(description="Do -h to see usage")
parser.add_argument('-d', '--directory', help='Directory where subfolders with input files are stored and where output files will be saved', default="")
parser.add_argument('-y', '--year', help='Data taking year (default: %(default)s)', default="2017")
parser.add_argument('-dB', dest="divideHistosBinomial", action='store_true', help="Use QCD+TTbar histograms with binomial statistics(default: %(default)s)", default=False)

args = parser.parse_args()

tdrstyle.setTDRStyle()
hnames = {"j3_SR_passFailJoined_boosted_nominal":{'title': 'Signal Region, Boosted'},
          "j3_VR_passFailJoined_boosted_nominal":{'title': 'Validation Region, Boosted'},
          "j3_SR_VR_Joined_passFailJoined_boosted_nominal":{'title': 'Signal + Validation Region, Boosted'},
          "j3_SR_passFailJoined_semiboosted_nominal":{'title': 'Signal Region, Semiboosted'},
          "j3_VR_passFailJoined_semiboosted_nominal":{'title': 'Validation Region, Semiboosted'},
          "j3_SR_VR_Joined_passFailJoined_semiboosted_nominal":{'title': 'Signal + Validation Region, Semiboosted'}
          }


directory = args.directory
year = args.year
divideSuffix = ""
if (args.divideHistosBinomial == True):
    divideSuffix = divideSuffix + "_binomial_errors"

print("directory = ", directory)
print("year = ", year)
print("divideSuffix = ", divideSuffix)

f_jetHT = ROOT.TFile(f"{directory}/JetHT_TriggerEff/TeffHistos.root")
h_jetHT = {}
for hname in hnames:
    name = hname + '_clone'
    h_jetHT[hname] = f_jetHT.Get(name)
    h_jetHT[hname].SetDirectory(0)
f_jetHT.Close()

f_TTbarQCD = ROOT.TFile(f"{directory}/trigBias_NormalizedQCDPlusTTbar/TeffHistos{divideSuffix}.root")
h_TTbarQCD = {}
for hname in hnames:
    h_TTbarQCD[hname] = f_TTbarQCD.Get(hname)
    h_TTbarQCD[hname].SetDirectory(0)
f_TTbarQCD.Close()

f_SingleMuon = ROOT.TFile(f"{directory}/trigBias_SingleMuon/TeffHistos.root")
h_SingleMuon = {}
for hname in hnames:
    name = hname + '_clone'
    h_SingleMuon[hname] = f_SingleMuon.Get(name)
    h_SingleMuon[hname].SetDirectory(0)
f_SingleMuon.Close()

c=ROOT.TCanvas("c","c", 500, 500)
#ROOT.gStyle.SetErrorX(1)
c.SetGrid(1)
x_desc = ROOT.gStyle.GetPadLeftMargin()+0.03

outdir = f"{directory}/comparisonPlots"
print("outdir = ",outdir)
try:
    os.makedirs(outdir, exist_ok=True)
except OSError:
    if not os.path.isdir(outdir):
        raise

for name in h_TTbarQCD:
    #leg = ROOT.TLegend(0.62, 0.8, 0.94, 0.9)
    leg = ROOT.TLegend(x_desc,
                       0.77,
                       x_desc+0.22,
                       0.87)
    

    leg.SetBorderSize(0)
    leg.SetTextSize(0.029)
    h_TTbarQCD[name].SetMinimum(0)
    h_TTbarQCD[name].SetMaximum(1.4)    
    h_TTbarQCD[name].GetXaxis().SetTitle("Trijet Mass (GeV)")
    h_TTbarQCD[name].GetYaxis().SetTitle("Efficiency")
    h_TTbarQCD[name].SetMarkerStyle(20)
    h_TTbarQCD[name].SetMarkerColor(ROOT.kBlue)
    h_TTbarQCD[name].SetLineColor(ROOT.kBlue)
    h_TTbarQCD[name].SetLineWidth(1)
#    h_TTbarQCD[name].Draw("hist P")
    plotOption = "hist P"   # to draw only points without error bars
    if (args.divideHistosBinomial == True):
        plotOption = "P E"   # to draw points with error bars
    h_TTbarQCD[name].Draw(plotOption)

    h_jetHT[name].SetMarkerStyle(22)
#   h_jetHT[name].Draw("sameP")   #comment this line when producing comparison plots using only SingleMuon and QCD+TTbar data

    h_SingleMuon[name].SetMarkerStyle(25)
    h_SingleMuon[name].SetMarkerColor(ROOT.kRed)
    h_SingleMuon[name].SetLineColor(ROOT.kRed)
    h_SingleMuon[name].SetLineWidth(1)
    h_SingleMuon[name].Draw("sameP")


#   leg.AddEntry(h_jetHT[name], 'JetHT', 'lep')  #comment this line when producing comparison plots using only SingleMuon and QCD+TTbar data
    leg.AddEntry(h_TTbarQCD[name], 'QCD + ttbar', 'lp')
    leg.AddEntry(h_SingleMuon[name], 'SingleMuon', 'lep')
    leg.Draw()
    ltx = ROOT.TLatex();
    ltx.SetNDC();
    ltx.SetTextFont(62);
    ltx.SetTextSize(0.04); 
    ltx.SetTextAlign(10);
    ltx.DrawLatex(x_desc, 0.88, hnames[name]['title']);
#    h_TTbarQCD[name].Draw("sameP")

    CMS_status("WiP", 'left')
    draw_title(f"({year}) 13.6 TeV", "right", 1)

#   plotName=f'{outdir}/' + name       #comment this line when producing comparison plots using only SingleMuon and QCD+TTbar data
    plotName=f'{outdir}/' + name + "_SingleMuon_QCDPlusTTbar" + divideSuffix

    c.SaveAs(plotName + '.pdf')
    c.SaveAs(plotName + '.png')
    

