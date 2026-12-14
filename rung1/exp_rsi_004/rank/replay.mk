# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
# Host-only isolation and comparison. All selection, construction, scoring
# and the decision use the source- and binary-pinned native tools.
.PHONY: memory-test panel snapshot cycle recall
PANEL ?= $(CONDUCTOR)/data/substrate_panel.tsv
READER = $(T) $(BOX) --ro-bind "$(O)/remember" /remember -- /remember
INPUTS = --ro-bind "$(CK)" "$(call bindpath,p_ck1)" --ro-bind "$(BPE)" "$(call bindpath,p_bpe)" --ro-bind "$(PARENT)" "$(call bindpath,p_sp14)"
memory-test: proof
	$(T) "$(OM4)" init2 "$(O)/sample"
	$(T) "$(OM4)" ingest2 "$(O)/sample" ../tests/circuits.tsv
	$(T) "$(OM4)" ingest2 "$(O)/sample" ../frontier/hold.tsv
	rc=0; $(READER) < "$(O)/sample" || rc=$$?; test $$rc = 75
	$(T) "$(OM4)" ingest2 "$(O)/sample" ../transfer/origin.tsv
	$(T) "$(OM4)" ingest2 "$(O)/sample" ../transfer/hold.tsv
	$(T) "$(OM4)" verify "$(O)/sample"
	$(READER) < "$(O)/sample"
	head -n2 hold.tsv > "$(O)/detached.tsv"
	sed 's/OMEV02=/OTHER=/' hold.tsv > "$(O)/root.tsv"
	sed 's/depends-on\t1000/depends-on\t999/' hold.tsv > "$(O)/weak.tsv"
	sed 's/basis=code-proof|file:/basis=code-proof|file:other-/' hold.tsv > "$(O)/basis.tsv"
	sed 's/2\t1265\t/2\t1255\t/' hold.tsv > "$(O)/tick.tsv"
	for c in detached root weak basis tick; do \
	  cp "$(O)/sample" "$(O)/$$c.map"; \
	  $(T) "$(OM4)" ingest2 "$(O)/$$c.map" "$(O)/$$c.tsv"; \
	  $(T) "$(OM4)" verify "$(O)/$$c.map"; \
	  rc=0; $(READER) < "$(O)/$$c.map" > "$(O)/refusal" || rc=$$?; test $$rc = 65; test ! -s "$(O)/refusal"; \
	done
	$(T) "$(OM4)" ingest2 "$(O)/sample" hold.tsv
	$(T) "$(OM4)" verify "$(O)/sample"
	rc=0; $(READER) < "$(O)/sample" || rc=$$?; test $$rc = 76
	rc=0; head -c 300 "$(O)/sample" | $(READER) || rc=$$?; test $$rc = 65
	@echo RANK_MEMORY_TEST_PASS

panel: check
	$(call pin,442534837047fc7d8a923b50f530b4e3d5f655aac8d1dfdec2b1f33296b14d29,$(PANEL))
	cat "$(PANEL)" $(R)/phrases.tsv > "$(O)/panel"
	$(call pin,830d516011128fe9246b06669289e652981fcdb876aa29bc7ec89aed0d6c0eff,$(O)/panel)
	head -n1 $(R)/reverse.tsv > "$(O)/accept"
	$(T) "$(O)/recheck" T < "$(O)/panel" | cmp - "$(O)/accept"
	sed 's/d_000/d_001/' "$(O)/panel" > "$(O)/alias"
	rc=0; $(T) "$(O)/recheck" T < "$(O)/alias" > "$(O)/bad" || rc=$$?; test $$rc = 65; test ! -s "$(O)/bad"
	chmod 400 "$(O)/panel"
	@echo RANK_PANEL_PASS

# The two earlier holds are still live. Run their native proof replays,
# input pins and independent selectors against one copy of the prior map.
snapshot: panel
	test -n "$(MAP)"
	cp "$(MAP)" "$(O)/prior"
	chmod 400 "$(O)/prior"
	$(T) "$(OM4)" verify "$(O)/prior"
	$(call pin,43a54ec6b019068398ea3508c3a570bad86548f43a69290f40245a38ea2a9a2f,../frontier/context.txt)
	$(call pin,2953dc8436e15fc8a3c151568973ef3890bf2cc066c21b33aaf2a23670c1da2b,../transfer/context.txt)
	$(MAKE) --no-print-directory -C ../frontier recall MAP="$(O)/prior" OUT="$(O)/frontier"
	$(MAKE) --no-print-directory -C ../transfer recall MAP="$(O)/prior" OUT="$(O)/transfer"
	cmp "$(O)/prior" "$(MAP)"

# Hold on the identical decision before any forward pass. No model,
# runtime weights or network mounted during the selector invocation.
recall: snapshot
	rc=0; $(READER) < "$(O)/prior" || rc=$$?; test $$rc = 76
	test ! -e "$(O)/build"; test ! -e "$(O)/memory.om4d2"
	cmp "$(O)/prior" "$(MAP)"
	@echo RANK_RECALL_PASS model_forwards=0 promotions=0

cycle: snapshot
	rc=0; $(READER) < "$(O)/prior" || rc=$$?; \
	if test $$rc = 76; then \
	  test ! -e "$(O)/build"; test ! -e "$(O)/memory.om4d2"; cmp "$(O)/prior" "$(MAP)"; \
	  echo RANK_RECALL_PASS model_forwards=0 promotions=0; exit 0; \
	fi; \
	test $$rc = 0; \
	$(T) $(BOX) $(INPUTS) --ro-bind "$(O)/dimension" /dimension -- /dimension > "$(O)/dimension.tsv"; \
	cmp "$(O)/dimension.tsv" $(R)/dimension.tsv; \
	mkdir -m 700 "$(O)/build"; \
	rc=0; timeout -k 10 600 $(BOX) $(INPUTS) --ro-bind "$(O)/ranks" /run/edit --bind "$(O)/build" /run/build --chdir /run -- /run/edit > "$(O)/design.tsv" || rc=$$?; \
	test $$rc = 77; cmp "$(O)/design.tsv" $(R)/design.tsv; \
	chmod 400 "$(O)/build/rank.sp" "$(O)/build/reverted.sp"; \
	cmp "$(PARENT)" "$(O)/build/reverted.sp"; \
	$(call pin,f507cc34376c55ef2cfa30803cc764d81718555d1838fbd2601caca1e5f4e149,$(O)/build/rank.sp); \
	rc=0; timeout -k 10 1500 $(BOX) $(INPUTS) --ro-bind "$(O)/recheck" /run/score --ro-bind "$(O)/build/rank.sp" /run/build/rank.sp --chdir /run -- /run/score < "$(O)/panel" > "$(O)/reverse.tsv" || rc=$$?; \
	test $$rc = 76; cmp "$(O)/reverse.tsv" $(R)/reverse.tsv; \
	$(call pin,f507cc34376c55ef2cfa30803cc764d81718555d1838fbd2601caca1e5f4e149,$(O)/build/rank.sp); \
	$(call pin,7c2834bb5e83d47bc20ca416b6120fc70e329094cceaad8bd54dbfd4bd6d5341,$(PARENT)); \
	$(call pin,f9d54a025c6c8bbf80d95060726c781c0d273d049bb533269bd1b3a8f1dada3a,$(CK)); \
	$(call pin,11e29e0978f5d5544eeab45dd6e58885d69b02dc2b5eb1dc09919e49efe925b1,$(BPE)); \
	cmp "$(PARENT)" "$(O)/build/reverted.sp"; \
	cat "$(O)/design.tsv" "$(O)/reverse.tsv" > "$(O)/replayed"; \
	rc=0; $(T) "$(O)/ranklog" < "$(O)/replayed" > "$(O)/decision" || rc=$$?; test $$rc = 76; \
	cmp "$(O)/decision" $(R)/report.tsv; \
	$(T) "$(O)/ranklog" --proof < "$(O)/replayed" | cmp - "$(O)/Rank.evp"; \
	$(T) "$(KERNEL)" --verify-v2 "$(O)/Rank.omev2" --no-axioms --require-root $(ROOT); \
	cp "$(O)/prior" "$(O)/next"; chmod 600 "$(O)/next"; \
	$(T) "$(OM4)" ingest2 "$(O)/next" hold.tsv; \
	$(T) "$(OM4)" verify "$(O)/next"; \
	rc=0; $(READER) < "$(O)/next" || rc=$$?; test $$rc = 76; \
	cp "$(O)/next" "$(O)/duplicate"; \
	$(T) "$(OM4)" ingest2 "$(O)/duplicate" hold.tsv; \
	cmp "$(O)/next" "$(O)/duplicate"; cmp "$(O)/prior" "$(MAP)"; \
	chmod 400 "$(O)/next" "$(O)/duplicate"; ln "$(O)/next" "$(O)/memory.om4d2"; \
	sha256sum "$(O)/prior" "$(O)/memory.om4d2"; \
	echo RANK_CYCLE_PASS transfer=REJECTED proposals=1 promotions=0
