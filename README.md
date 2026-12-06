# ForgeBench — Innodata AI Hackathon

**Track 1: Coding Task Factory | MD Shish**

Repository-grounded, deterministic feature benchmark generator for [Click](https://github.com/pallets/click). Five semantic blueprints produce task instructions, reference patches, feature tests, full upstream regression test invocation, Docker environments, Harbor metadata and a hash manifest.

## Run

```sh
git clone https://github.com/pallets/click.git click-baseline
cd click-baseline
git checkout --detach 1d038f270701498433cb432f54db89f95f07a845
python -m pip install -e . pytest
cd ..
python factory.py --repo click-baseline
python -m pip install 'harbor==0.25.*'
for task in tasks/*/; do
  harbor run -p "$task" -a nop -k 1 -o evidence/nop --no-delete -y
  harbor run -p "$task" -a oracle -k 1 -o evidence/oracle --no-delete -y
done
```

Run with Docker available. Draft output without baseline verification: `python factory.py --draft`.

## Five independent behaviors

| Feature | Domain |
|---|---|
| DelimitedChoice | Typed parsing |
| AliasGroup | Command dispatch |
| DependentCommand | Option dependencies |
| format_table | Output formatting |
| ResponseFileCommand | Response file parsing |

## Evidence and limitations

The public repository includes the generator; the separately delivered downloadable prototype ZIP contains a more extensive test suite, generated tasks and raw local smoke/mutation logs. Local checks on installed Click 8.1.8 passed for the five reference features and detected five mutations. The published generator is a compact variant, not identical to that tested ZIP. The selected Click commit has been identified, but the pinned checkout's complete suite and Harbor Docker nop/oracle runs have not been executed in this environment. Expected Harbor rewards are 0 and 1 respectively, not measured rewards. Feature novelty against current upstream needs review. The factory uses authored semantic blueprints, not autonomous LLM discovery. AI development assistance: ChatGPT; no API key needed at runtime.

## Previous project video reference

The [YouTube video](https://www.youtube.com/watch?v=LAqIZti9J88) demonstrates **Rapid-Rugger**, a separate, earlier India Runs on Voice hackathon project. Its matching source code and setup instructions are available in the [original Rapid-Rugger repository](https://github.com/MDShish/Rapid-Rugger). This video is a previous-project reference, not validation or a walkthrough of ForgeBench. A ForgeBench-specific walkthrough has not yet been recorded.

Upstream Click is BSD-3-Clause.
