"""Lexique de termes de méthode (racines telles que produites par textproc.terms). Sert à tester un poids réduit automatique."""
from textproc import terms
PHRASES = """fsqca; qca; qualitative comparative analysis; fuzzy set; regression; regressions; panel data; panel regression; structural equation modeling; structural equation modelling; sem; pls; pls sem;
partial least squares; ordinary least squares; ols; gmm; generalized method of moments; difference in differences; fixed effects model; random effects; instrumental variable; instrumental variables; two stage least squares; 2sls;
survey; questionnaire; questionnaires; interviews; semi structured interviews; in depth interviews; case study; case studies; multiple case study; meta analysis; systematic literature review; systematic review; bibliometric analysis; bibliometric;
content analysis; thematic analysis; grounded theory; ethnography; ethnographic; netnography; experiment; experiments; online experiment; field experiment; laboratory experiment; quasi experiment; natural experiment; propensity score matching;
quantile regression; logistic regression; logit; probit; tobit; anova; factor analysis; confirmatory factor analysis; exploratory factor analysis; longitudinal; cross sectional; sample; empirical; empirically; quantitative; qualitative; mixed methods;
necessary condition analysis; nca; multilevel; hierarchical linear modeling; bootstrap; bootstrapping; robustness; robustness checks; endogeneity; time series; monte carlo simulation; event study; delphi; conjoint analysis; hypotheses; hypothesis;
moderating; mediating; mediation; moderation; mediator; moderator; respondents; dataset; econometric; estimation; estimates; descriptive statistics; correlation; statistical; statistically significant; text mining; machine learning methods"""
METHOD_TERMS = set()
for p in PHRASES.replace('\n', ' ').split(';'):
    ts = terms(p.strip())
    uni = [t for t in ts if '_' not in t]; bi = [t for t in ts if '_' in t]
    if len(uni) == 1: METHOD_TERMS.update(uni)
    METHOD_TERMS.update(bi)
