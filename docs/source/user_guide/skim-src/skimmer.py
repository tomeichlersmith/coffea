from pathlib import Path
import hashlib
import awkward as ak
import hist
import uproot

from coffea import processor
from coffea.nanoevents import NanoAODSchema


class Skimmer(processor.ProcessorABC):
    def __init__(self, *, intermediate_dir = None):
        self.intermediate_dir = Path(intermediate_dir)

    def process(self, events):
        # use hash to erase the special characters but
        # keep unique ID for a specific file
        m = hashlib.md5()
        m.update(events.metadata["dataset"].encode("utf8"))
        m.update(events.metadata["filename"].encode("utf8"))
        fid = "skim_{fid}_{entrystart}_{entrystop}.root".format(
            **events.metadata,
            fid = m.hexdigest()
        )
        if (self.intermediate_dir / fid).is_file():
            return {}

        dataset = events.metadata["dataset"]

        h_nmuons = hist.Hist.new.Integer(0, 10, name="nmuons", label="N Muons").Double()
        h_nospairs = hist.Hist.new.Integer(0, 5, name="nospairs", label="N Opposite-Sign Muon Pairs").Double()

        muons = events.Muon
        h_nmuons.fill(nmuons=ak.num(muons))
        # 1. get all possible pairs of muons
        dimuons = ak.combinations(muons, 2, fields=["lead", "trail"])
        # 2. only use pairs where the muons are opposite-charges
        dimuons = dimuons[dimuons.lead.charge != dimuons.trail.charge]
        h_nospairs.fill(ak.num(dimuons))

        # slim events array by selecting out only certain events
        # and dropping certain columns
        slim = events[ak.num(dimuons)>0]
        for drop in ["GenPart", "Jet", "HLT", "L1", "CorrT1METJet", "LHEPart"]:
            slim = ak.without_field(slim, drop)

        # use hash to erase the special characters but
        # keep unique ID for a specific file
        m = hashlib.md5()
        m.update(events.metadata["dataset"].encode("utf8"))
        m.update(events.metadata["filename"].encode("utf8"))
        fid = "skim_{fid}_{entrystart}_{entrystop}.root".format(
            **events.metadata,
            fid = m.hexdigest()
        )
        # uproot.recreate creates necessary filesystem directories if needed
        with uproot.recreate(self.intermediate_dir / fid) as fout:
            # in coffea 2026.7.0 and later
            fout["Events"] = NanoAODSchema.uproot_writeable(slim)

        return {
            dataset: {
                "h_nmuons": h_nmuons,
                "h_nospairs": h_nospairs,
            }
        }

    def postprocess(self, result):
        # merge intermediate files?
        # copy to EOS with XRootD python module?
        pass
