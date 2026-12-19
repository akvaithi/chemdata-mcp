Dear Editor,

Please consider the enclosed manuscript, "Can a Local Open Model with Domain Tools Answer
Chemical-Engineering Property Questions? A Benchmark against a Frontier Model with and without
Web Search", for publication in the Journal of Chemical Information and Modeling as an Article.

Laboratories increasingly ask language-model agents for thermophysical property data, but many
cannot send proprietary process data to a hosted model or pay per query at scale. We built an open
Model Context Protocol server that returns sourced property values and abstains when no
trustworthy value exists, and tested it on 194 locked questions whose references were checked
against NIST, IAPWS and published mixture measurements, under a pre-registered analysis plan.

Given the server, a 7.5B open model running offline on one consumer GPU went from 8% to 68%
correct, statistically indistinguishable from a frontier model answering from memory (70%) and
ahead of it on property look-ups and measured mixtures, with fewer confident wrong answers. A
frontier model with web search remained the most accurate (95%), and we report plainly that our
pre-registered claim that the server beats web search for a frontier model was not supported.
We think the result, a practical, auditable path to accurate property data on local hardware,
and the open benchmark will interest readers of the Journal of Chemical Information and Modeling.

The code, questions, raw run records and analysis scripts are available at
https://github.com/akvaithi/chemdata-mcp. The manuscript has not been published or submitted
elsewhere. A preprint has been posted on ChemRxiv [DOI to add once moderation finishes].

Suggested reviewers: [names and emails, optional]

Sincerely,
Arun Vaithianathan
Artie McFerrin Department of Chemical Engineering, Texas A&M University
akvaithi@tamu.edu | ORCID 0009-0000-1139-1682
