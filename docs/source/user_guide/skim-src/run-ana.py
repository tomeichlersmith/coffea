import json

# my analysis code
from dimuonmass import DiMuonMassCalculator

# necessary coffea infrastructure support
from coffea import processor
from coffea.nanoevents import NanoAODSchema
from coffea.util import save

with open("skim-input-sample.json") as f:
    fileset = json.load(f)

runner = processor.Runner(
    executor=processor.IterativeExecutor(),
    schema=NanoAODSchema,
    savemetrics=True,
)

result, metrics = runner(fileset, processor_instance=DiMuonMassCalculator())
print(metrics)
print(result)
save(result, "dimuonmass.coffea")
