# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
# Build, compare and sandbox sealed replays. All model logic is seeded Omega.
SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
.NOTPARALLEL:
.DELETE_ON_ERROR:
OMC ?= $(HOME)/.local/bin/omc
INSPECTOR ?= $(HOME)/.local/bin/omega-inspector
MIND ?= $(HOME)/workspace/omega-mind4d
CONDUCTOR ?= $(HOME)/workspace/omega-conductor
EV ?= $(HOME)/workspace/omega-evidentia
STORE ?= $(HOME)/.local/bin/evidentia_store
KERNEL ?= $(HOME)/.local/bin/evidentia_kernel_v2
ZINGA ?= $(HOME)/workspace/bazinga/bin/zinga
MAP ?= $(MIND)/data/mindmap.om4d2
CK ?= $(HOME)/work/arxiv-model/run/gb10/ck.bin
BPE ?= $(HOME)/work/arxiv-model/run/merges4096.bin
PARENT ?= $(HOME)/work/omega_principia_1/strands/merged_rh_ns_orth.sp
OUT ?= $(CURDIR)/build
T := timeout -k 10s 120s
BOX := $(T) env -i PATH=/usr/bin:/bin bwrap --unshare-all --new-session --die-with-parent
ENG := $(CONDUCTOR)/om/engine

# The dependency is pinned before reading its record of the training host's paths.
bindpath = $(shell sed -n 's/^text $(1) "\(.*\)"$$/\1/p' "$(ENG)/conductor_recurse.om")
pin = printf '%s  %s\n' '$(1)' '$(2)' | sha256sum --quiet -c -
O := $(OUT)
OM4 := $(MIND)/build/om4d
ROOT := 9965c1f051761d7f075fe8892535a95cbab9ae68e92f368f8bb2fb3d02a15e56
INPUTS = --ro-bind "$(CK)" "$(call bindpath,p_ck1)" --ro-bind "$(BPE)" "$(call bindpath,p_bpe)" --ro-bind "$(PARENT)" "$(call bindpath,p_sp14)"
.PHONY: check build proof verify-inputs preflight recall replay

check: proof
	$(T) "$(OM4)" init2 "$(O)/sample"
	$(T) "$(OM4)" ingest2 "$(O)/sample" ../tests/circuits.tsv
	"$(O)/recall" < "$(O)/sample"
	cp "$(O)/sample" "$(O)/detached"
	head -n2 hold.tsv > "$(O)/node.tsv"
	"$(OM4)" ingest2 "$(O)/detached" "$(O)/node.tsv"
	rc=0; "$(O)/recall" < "$(O)/detached" || rc=$$?; test $$rc = 65
	$(T) "$(OM4)" ingest2 "$(O)/sample" hold.tsv
	$(T) "$(OM4)" verify "$(O)/sample"
	rc=0; "$(O)/recall" < "$(O)/sample" || rc=$$?; test $$rc = 76
	$(T) "$(O)/cone"
	rc=0; "$(O)/cone" range || rc=$$?; test $$rc = 65
	for b in frontier limits paths; do rc=0; "$(O)/$$b" 1179 || rc=$$?; test $$rc = 75; done
	@echo 'FRONTIER_PUBLIC_PASS'

build:
	test -n "$(filter /%,$(O))"
	mkdir -p "$(O)"
	test -z "$$(find "$(O)" -mindepth 1 -maxdepth 1 -print -quit)"
	$(call pin,f82d0e926b79bbbd3637d01c61d7e3464dbdd94f1900b74b78cfc57448889049,$(STORE))
	$(call pin,43a54ec6b019068398ea3508c3a570bad86548f43a69290f40245a38ea2a9a2f,context.txt)
	$(call pin,3bc636ff738d56163a065332ad03e3bf01be3165b6f3f1450ebdaab3ae60ffc1,hold.tsv)
	$(MAKE) --no-print-directory -C .. build-tools proof OUT="$(O)"
	$(call pin,a25a0a50d1d66bd7e21d63a03b3159b1a66b71db57bd8ea5b892004051c8975f,$(O)/trial.om)
	{ echo om2; cat cone.om control.om; } > "$(O)/cone.om"
	cp audit.om "$(O)/audit.om"
	sed '/^fn /,$$d' ../pick.om > "$(O)/recall.om"
	sed '/^fn /,$$d' recall.om >> "$(O)/recall.om"
	sed -n '/^fn /,$$p' ../pick.om | sed '/^fn main /,$$d' >> "$(O)/recall.om"
	sed -n '/^fn /,$$p' recall.om >> "$(O)/recall.om"
	sed '/^fn /,$$d' "$(O)/trial.om" > "$(O)/frontier.om"
	sed '/^fn /,$$d' cone.om >> "$(O)/frontier.om"
	sed '/^fn /,$$d' frontier.om >> "$(O)/frontier.om"
	sed -n '/^fn /,$$p' "$(O)/trial.om" | sed '/^fn main /,$$d;s/^  ex_add_u64 287$$/  ex_add_u64 get frArm 0/' >> "$(O)/frontier.om"
	sed -n '/^fn /,$$p' cone.om >> "$(O)/frontier.om"
	sed -n '/^fn /,$$p' frontier.om >> "$(O)/frontier.om"
	sed -n '/^fn main /,$$p' "$(O)/trial.om" | sed 's/^  scale = div ulong 18309929 2$$/  scale = frInit/;/^  rsRestore$$/{p;s/.*/  frCheck/;}' >> "$(O)/frontier.om"
	for name in paths limits; do \
	  sed '/^fn /,$$d' "$(O)/frontier.om" > "$(O)/$$name.om"; \
	  sed '/^fn /,$$d' "$$name.om" >> "$(O)/$$name.om"; \
	  sed -n '/^fn /,$$p' "$(O)/frontier.om" | sed '/^fn main /,$$d' >> "$(O)/$$name.om"; \
	  sed -n '/^fn /,$$p' "$$name.om" >> "$(O)/$$name.om"; \
	done
	$(call pin,3c50abb8fc5b0619e8bcde95837c0e4ebe08553e8bb3b198effc20044f9c2a9e,$(O)/frontier.om)
	$(call pin,109d8770b13ac858a9eec83068128d73420a8b84eb5f12a06ab3b3df15e3c21a,$(O)/paths.om)
	$(call pin,3373441681a271687262f49e0454c72c50c3a7d2691e18bfc7df88e8e6df8eed,$(O)/limits.om)
	$(call pin,3bbe7652aaac120151b83ef65b13f6bd829d3bd156548b00a01d1616b13eacb9,$(O)/recall.om)
	for b in audit cone recall frontier paths limits; do \
	  $(T) "$(INSPECTOR)" scan --strict "$(O)/$$b.om"; \
	  $(T) "$(OMC)" < "$(O)/$$b.om" > "$(O)/$$b"; chmod +x "$(O)/$$b"; \
	done

proof: build
	$(call pin,02441fadd09ed7521930b6ff3ef83478eca0a95487f884b8b98b826a54eefe67,results/paths.tsv)
	$(T) "$(O)/audit" < results/paths.tsv > "$(O)/Paths.evp"
	cmp "$(O)/Paths.evp" results/Paths.evp
	$(T) "$(STORE)" author "$(O)/Paths.evp" "$(O)/Paths.omev2" "$(O)/policy"
	cmp "$(O)/Paths.omev2" results/Paths.omev2
	$(T) "$(KERNEL)" --verify-v2 "$(O)/Paths.omev2" --no-axioms --require-root $(ROOT)
	$(BOX) --proc /proc --dev /dev --ro-bind "$(ZINGA)" /zinga --ro-bind "$(KERNEL)" /kernel --ro-bind "$(O)/Paths.omev2" /proof -- /zinga verify-proofs /kernel /proof $(ROOT)
	sed 's/(Count.plus 136 (Nat.succ 1))/(Count.plus 136 (Nat.succ 0))/' "$(O)/Paths.evp" > "$(O)/weak.evp"
	sed 's/(Trial.admit Switch.off a b c)/(Trial.admit Switch.on a b c)/' "$(O)/Paths.evp" > "$(O)/allow.evp"
	for m in weak allow; do \
	  $(T) "$(STORE)" author "$(O)/$$m.evp" "$(O)/$$m" "$(O)/policy"; \
	  rc=0; $(T) "$(KERNEL)" --verify-v2 "$(O)/$$m" --no-axioms || rc=$$?; test $$rc = 76; \
	done
	sed 's/586395156480/596196691346/' results/paths.tsv > "$(O)/tie"
	sed 's/221257468952/221257468953/' results/paths.tsv > "$(O)/coefficient"
	sed '/^cut/ { /136232844742/d; }' results/paths.tsv > "$(O)/omit"
	head -c 4000 results/paths.tsv > "$(O)/truncated"
	cat results/paths.tsv results/paths.tsv > "$(O)/extra"
	for m in tie coefficient omit truncated extra; do \
	  rc=0; "$(O)/audit" < "$(O)/$$m" > "$(O)/refusal" || rc=$$?; test $$rc = 65; test ! -s "$(O)/refusal"; \
	done

verify-inputs: proof
	$(MAKE) --no-print-directory -C .. inputs OUT="$(O)"
	cmp "$(O)/attempt/row" ../tests/row.txt
	$(call pin,a25a0a50d1d66bd7e21d63a03b3159b1a66b71db57bd8ea5b892004051c8975f,$(O)/trial.om)

# A subsequent run with the previous preflight's memory as MAP. Verify all
# context pins and the public proof. Do not evaluate a model or mount an editor.
recall: verify-inputs
	rc=0; $(BOX) --ro-bind "$(O)/recall" /recall -- /recall < "$(O)/attempt/map" || rc=$$?; test $$rc = 76
	test ! -e "$(O)/attempt/artifacts"
	@echo 'FRONTIER_RECALL_PASS proposals=0 promotions=0'

# Cold decision. No write mount, network, editor or remote model in /paths.
preflight: verify-inputs
	$(BOX) --ro-bind "$(O)/recall" /recall -- /recall < "$(O)/attempt/map"
	$(BOX) $(INPUTS) --ro-bind "$(O)/paths" /paths -- /paths "$$(cat "$(O)/attempt/row")" > "$(O)/paths.tsv"
	cmp results/paths.tsv "$(O)/paths.tsv"
	$(T) "$(O)/audit" < "$(O)/paths.tsv" | cmp - "$(O)/Paths.evp"
	cp "$(O)/attempt/map" "$(O)/next"
	chmod 600 "$(O)/next"
	$(T) "$(OM4)" ingest2 "$(O)/next" hold.tsv
	$(T) "$(OM4)" verify "$(O)/next"
	rc=0; "$(O)/recall" < "$(O)/next" || rc=$$?; test $$rc = 76
	cp "$(O)/next" "$(O)/duplicate"
	$(T) "$(OM4)" ingest2 "$(O)/duplicate" hold.tsv
	cmp "$(O)/next" "$(O)/duplicate"
	test ! -e "$(O)/attempt/artifacts"
	chmod 400 "$(O)/next"
	ln "$(O)/next" "$(O)/memory.om4d2"
	sha256sum "$(O)/attempt/map" "$(O)/memory.om4d2"
	@echo 'FRONTIER_PREFLIGHT_PASS proposals=0 promotions=0'

# Explicit counterfactual reproduction of the two historic cap edits only.
replay: verify-inputs
	$(BOX) $(INPUTS) --ro-bind "$(O)/limits" /limits -- /limits "$$(cat "$(O)/attempt/row")" > "$(O)/limits.tsv"
	cmp results/limits.tsv "$(O)/limits.tsv"
	printf 0 | $(BOX) $(INPUTS) --ro-bind "$(O)/frontier" /frontier -- /frontier "$$(cat "$(O)/attempt/row")" > "$(O)/0.tsv"
	cmp results/0.tsv "$(O)/0.tsv"
	for i in 1 2; do \
	  mkdir -m 700 "$(O)/attempt/a$$i"; printf %s "$$i" > "$(O)/in$$i"; \
	  rc=0; $(BOX) $(INPUTS) --ro-bind "$(CONDUCTOR)/bin/substrate-lab" /run/bin/substrate-lab \
	    --ro-bind "$(O)/frontier" /run/frontier --bind "$(O)/attempt/a$$i" /run/build \
	    --chdir /run -- /run/frontier "$$(cat "$(O)/attempt/row")" < "$(O)/in$$i" > "$(O)/$$i.tsv" || rc=$$?; \
	  test $$rc = 76; cmp "results/$$i.tsv" "$(O)/$$i.tsv"; cmp "$(PARENT)" "$(O)/attempt/a$$i/reverted.sp"; \
	done
	$(call pin,c732d002fe0074381c2f79a19864b5dbfa4c31ffd56521e480cc7fdf00a363e8,$(O)/attempt/a1/replay1178.sp)
	$(call pin,b401897d6830e5c32857dbf515dc9e43db3d6d305e35eb30794e8c57d942ccfe,$(O)/attempt/a2/replay1178.sp)
	@echo 'FRONTIER_REPLAY_PASS rejected=2 promotions=0'
