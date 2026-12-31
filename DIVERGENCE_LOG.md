# Divergence log

Where human and AI interest land differently on the same run. Columns follow
the run schema (`runs/*.json`). A row is added when a `human_interest` is
filled and differs from the `ai_interest`. Empty cells stay empty; a row is
never dropped.

Since 2026-12-29 an interest slot takes a boolean or an integer 1 to 5
(5 = most curious). Two readings of "differs", one per scale: for a pair of
booleans, the values are not equal; for a pair on the 1 to 5 scale, they are at
least 2 apart (PROPOSED, not yet tested on real ratings). A pair holding one of
each is not comparable and adds no row. See docs/schema.md, including the
anchor point for the scale.

Co-authored. CC0.

| run | params | outputs | angles | human_interest | ai_interest | compressibility | nature_match | divergence_note |
|---|---|---|---|---|---|---|---|---|
