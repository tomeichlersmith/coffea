from pathlib import Path
import hashlib
import awkward as ak
import hist
import uproot

from coffea import processor


def is_root_compat(a):
    """is input array a flat or 1-d jagged?"""
    t = ak.type(a)
    if isinstance(t, ak.types.ArrayType):
        if isinstance(t.content, ak.types.NumpyType):
            return True
        if isinstance(t.content, ak.types.ListType) and isinstance(t.content.content, ak.types.NumpyType):
            return True
    return False


def uproot_writeable(events, *, drop = []):
    """restrict columns of input array to columns that uproot can write compactly

    Parameters
    ----------
    events: ak.Array
        as the name implies, we assume this is event-level array, but
        technically this can work with any array of Records
    drop: list[str]
        list of field names to drop no matter if they are writeable or not
    """
    out = {}
    for field in events.fields:
        if field in drop:
            continue
        if events[field].fields:
            out[field] = ak.zip(
                    {
                        n : ak.without_parameters(events[field][n])
                        for n in events[field].fields
                        if is_root_compat(events[field][n])
                    }
            )
        else:
            out[field] = ak.to_packed(ak.without_parameters(events[field]))
    return out



class Skimmer(processor.ProcessorABC):
    def __init__(self, *, intermediate_dir = None):
        self.intermediate_dir = Path(intermediate_dir)

    def process(self, events):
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

        # use hash to erase the special characters but
        # keep unique ID for a specific file
        m = hashlib.md5()
        m.update(events.metadata["dataset"].encode("utf8"))
        m.update(events.metadata["filename"].encode("utf8"))
        fid = "skim_{fid}_{entrystart}_{entrystop}.root".format(
            **events.metadata,
            fid = m.hexdigest()
        )
        # uproot.recreate creates necessary directories if needed
        with uproot.recreate(self.intermediate_dir / fid) as fout:
            fout["Events"] = uproot_writeable(
                events[ak.num(dimuons)>0],
                drop = ["GenPart", "Jet", "HLT", "LHEPdgWeight", "L1", "CorrT1METJet", "LHEPart"]
            )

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
