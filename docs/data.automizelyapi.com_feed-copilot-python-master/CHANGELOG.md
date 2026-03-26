## v0.3.13

#### Released on Mar 20th 2026

* Add a debug script for ADK.
* Remove the dependency on Langfuse key for local development.
* Support loading and debugging prompts locally.
* Support bulk edit for recommending attributes, and add /recommend-attributes endpoint.
* Add --port parameter for starting the server to avoid conflicts with other local interfaces.
* Print necessary logs when starting the server for easier verification.

## v0.3.12

#### Released on Feb 27th 2026

* Fix AIGC client and jailbreak detector for LLM Gateway.

## v0.3.11

#### Released on Feb 10th 2026

* Add user context to copilot.

## v0.3.10

#### Released on Feb 5th 2026

* Update listing data filter to include page and limit parameters for frontend.
* Modify feedback parameters to use a float between 0 and 1 for future LLM evaluation.

## v0.3.9

#### Released on Jan 30th 2026

* Update combined listing definition.
* Add bundle logic.
* Optimize prompt.

## v0.3.8

#### Released on Jan 27th 2026

* Update dependencies.

## v0.3.7

#### Released on Jan 27th 2026

* Add tools for querying listing performance, audit versions and feed events.
* Add planning tool.

## v0.3.6

#### Released on Jan 14th 2026

* Change LLM gateway.
* Add LLM request gateway header to count usage.
* Update poetry to version 1.8.5.
* Update agui-adk version to 0.4.1.

## v0.3.5

#### Released on Jan 4th 2026

* Change session service from spanner to infra.
* Update system prompt.
* Add feedback endpoint.
* Modify some base functions for tools.

## v0.3.4

#### Released on Dec 16th 2025

* Downgrade google-cloud-spanner to 3.59.0 to disable built-in metrics.

## v0.3.3

#### Released on Dec 16th 2025

* Add knowledge module to agent.
* Add products center get product detail tool to agent.
* Remove user confirmation for `map_products` action.

## v0.3.2

#### Released on Dec 11th 2025

* Fix spanner name for prod project.

## v0.3.1

#### Released on Dec 11th 2025

* Fix spanner name for prod project.

## v0.3.0

#### Released on Dec 11th 2025

* MVP.
