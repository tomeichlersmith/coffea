import json

# my analysis code
from skimmer import Skimmer

# necessary coffea infrastructure support
from coffea import processor
from coffea.nanoevents import NanoAODSchema
from coffea.util import save

import uproot

with open("input-sample.json") as f:
    fileset = json.load(f)

runner = processor.Runner(
    executor=processor.IterativeExecutor(),
    schema=NanoAODSchema,
    savemetrics=True,
)
result, metrics = runner(
        fileset,
        processor_instance=Skimmer(
            intermediate_dir = '/uscms_data/d3/teichler/dimuon-skim'
        )
    )
print(metrics)
save(result, "skim-selections.coffea")
