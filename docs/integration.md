# SecureQuant Lab integration architecture

[Home](../README.md) · [Visual dataflow](assets/integration.svg)

| Producer | Exact upstream revision | Output consumed |
|---|---|---|
| [MarketSentinel](https://github.com/SatenderKumar3024/marketsentinel-ai-surveillance/tree/4fc052ed7c2efb60aa88ad863cc9ccb4beb21105) | 4fc052e | pipeline.run synthetic incident records |
| [TradeShield](https://github.com/SatenderKumar3024/tradeshield-api-security-lab/tree/82166b1087b938fec7b0490926999d21639df7bb) | 82166b1 | Lab.handle decision events and analyzeNext reviews |
| [ModelFortress](https://github.com/SatenderKumar3024/modelfortress-ai-security-lab/tree/1b68121d29c7fb638ffba36ab321bd0c18d2f79a) | 1b68121 | Actual signed release verification and controlled tamper rejection |

The integration CI job checks out the three pinned public repositories, runs their actual engines, exports synthetic results, then normalizes and ingests those results in QuantSOC. It verifies alert creation, repeat delivery and no false cross-source identity joins. Generated evidence is stored under integrations/generated after successful release verification.

## Mapping and identity
MarketSentinel surveillance indicators, integrity failures and unavailable models remain distinct. TradeShield explicit authorization/credential denials and REVIEW model outputs have distinct event categories. Other decisions are recorded but do not automatically indicate malicious activity. Imported source identity and event identifiers are namespaced by producer and run. No cross-source identity link is inferred from equal account labels. The synthetic correlation scenario deliberately uses a shared test entity.

Source engines use relative sequence numbers, not wall clock. QuantSOC assigns a fixed synthetic UTC anchor plus row index. Receipts record SHA-256 of export bytes, pinned source revision (as declared by export), run ID and per-row mapping. That digest does not authenticate the producer; the CI checkout verifies code provenance by revision, not data signatures. The CLI trusts a local operator and accepts synthetic exports only; upstream verification is separate. No live streaming, network broker, real identity mapping or production ModelFortress deployment is claimed. The ModelFortress exporter runs in a separate virtual environment to avoid conflicting dependency pins.

## Run locally
Clone the three linked repositories at their pinned commits. Install MarketSentinel dependencies in an isolated Python environment. Execute from QuantSOC root:

~~~bash
mkdir -p integrations/generated
python integrations/export_market.py ../marketsentinel-ai-surveillance integrations/generated/market-export.json
node integrations/export_trade.mjs ../tradeshield-api-security-lab integrations/generated/trade-export.json
python -m venv .model-env
# Install ModelFortress requirements into .model-env, then activate it for export only.
.model-env/bin/python integrations/export_model.py ../modelfortress-ai-security-lab integrations/generated/model-export.json
python integrations/verify.py integrations/generated
python -m quantsoc.adapters MarketSentinel integrations/generated/market-export.json --db quantsoc.db
python -m quantsoc.adapters TradeShield integrations/generated/trade-export.json --db quantsoc.db
python -m quantsoc.adapters ModelFortress integrations/generated/model-export.json --db quantsoc.db
python -m quantsoc.server
~~~

The CLI imports one event transaction at a time; partial batch acceptance is possible on storage errors. Use the same raw export and run ID for replay. The import receipt maps source IDs to normalized evidence. Use unique upstream run IDs for materially changed experiments.
