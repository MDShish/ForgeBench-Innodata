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

**Live RapidRugger storefront** · [rapidrugger.me](https://rapidrugger.me/)

RapidRugger is a mobile-first storefront for carpets, runners, and doormats. Shoppers can explore the catalog, preview rugs in an interactive 3D Rug Room, and check delivery eligibility in Bengaluru.

<details>
<summary>RapidRugger web architecture</summary>

```mermaid
flowchart TD
  C["Customer browser"] -->|HTTPS| W["Cloudflare Worker"]
  C --> S["Catalog-aware shopper"]
  S -->|Product lookup| W
  W -->|Catalog and order requests| A["Google Apps Script"]
  W -->|Express-order records| D["Cloudflare D1"]
```

| Layer | Responsibility |
| --- | --- |
| Storefront | Product discovery and filtering, shopping bag, and order request forms. The Rug Room lets shoppers preview rugs in a customizable space. |
| Shopping assistant | Uses catalog attributes and availability to answer text and voice queries and suggest products. |
| Edge application | Serves the storefront at the custom domain and routes storefront requests to the store service. |
| Store service and admin | Handles catalog, inventory, and order workflows. The admin workspace gives authorized staff a place to update stock and review requests. |
| Express delivery | Checks Bengaluru delivery eligibility. For Rugs in Minutes, checkout checks the address, revalidates stock and the order total, and saves express-order details in D1. |

</details>

Upstream Click is BSD-3-Clause.
