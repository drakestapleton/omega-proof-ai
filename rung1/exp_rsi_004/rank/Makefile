# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
# Build, compare and sandbox the diagnostic. No access to the sealed test.
# Check the archived CPU-only verdict against the fresh theory reports.
# gpu_verdict: NOT_RUN
# lean_version: 4.36.0
# sorry_count: 0
# native_decide_count: 0
# axioms: [propext, Classical.choice, Quot.sound]
# broken_model_controls: 6/6 refuted (REFUTED_AS_EXPECTED)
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
MAP ?=
CK ?= $(HOME)/work/arxiv-model/run/gb10/ck.bin
BPE ?= $(HOME)/work/arxiv-model/run/merges4096.bin
PARENT ?= $(HOME)/work/omega_principia_1/strands/merged_rh_ns_orth.sp
OUT ?= $(CURDIR)/build
T := timeout -k 10s 120s
BOX := env -i PATH=/usr/bin:/bin bwrap --unshare-all --new-session --die-with-parent
ENG := $(CONDUCTOR)/om/engine

# The dependency is pinned before reading its record of the training host's paths.
bindpath = $(shell sed -n 's/^text $(1) "\(.*\)"$$/\1/p' "$(ENG)/conductor_recurse.om")
pin = printf '%s  %s\n' '$(1)' '$(2)' | sha256sum --quiet -c -
O := $(OUT)
OM4 := $(MIND)/build/om4d
MV ?= $(HOME)/omega-mv
ALT ?= $(HOME)/.local/bin/omc-6c562dd1
MATHLIB ?= $(HOME)/work/mathlib4-shared
ROOT := 10b40d378cd61acc23bcfcbc96c1630a263f65f93677165c96ceec23e48dddf6
R := results
S := $(MV)/seed/ng/sha256.om
NAMES := dimension ranks phrases recheck ranklog remember
.PHONY: build check proof theory geometry compatibility

# Same pinned Conductor functions as the original trial. Omit the old
# one-row editor and external execution paths. Never change that source.
define model
  { sed '/^fn /,$$d;$(if $(filter dimension,$(1)),,s!build/replay1178.sp!build/rank.sp!)' "$(O)/base/trial.om"; \
    for f in $(2); do sed '/^fn /,$$d' "$$f"; done; \
    sed -n '/^fn /,$$p' "$(O)/base/trial.om" | sed '/^fn crLocal /,/^fn s3_run_trunk /{ /^fn s3_run_trunk /!d; }; /^fn crFresh /,/^fn crExtract /{ /^fn crExtract /!d; }; /^fn crStageThree /,/^fn crFinite /{ /^fn crFinite /!d; }; /^fn rsApply /,$$d'; \
    for f in $(2); do sed -n '/^fn /,$$p' "$$f"; done; } > "$(O)/$(1).om"
endef

build:
	test -n "$(filter /%,$(O))"
	mkdir -p -m 700 "$(O)"
	test -z "$$(find "$(O)" -mindepth 1 -maxdepth 1 -print -quit)"
	sha256sum --quiet -c SHA256SUMS.txt
	$(call pin,12977aa0897f5806fbfd4cbeba2e7bd41d8b08cc9cf5abe0cef4710776e183bc,context.txt)
	$(call pin,d5efa2b4cb835f724962ded7e4e5b4d31cf7210aa598c0b726b830e2fc2e56b3,hold.tsv)
	$(call pin,d1493267d0c2e5f574c0a5634e81e122b17322ac05f67b3b3a8034bc39097c5e,$(S))
	$(MAKE) --no-print-directory -C .. build-tools OUT="$(O)/base"
	$(call pin,a25a0a50d1d66bd7e21d63a03b3159b1a66b71db57bd8ea5b892004051c8975f,$(O)/base/trial.om)
	$(call model,dimension,geometry.om diagnose.om)
	$(call model,ranks,geometry.om direct.om pack.om greedy.om)
	$(call model,recheck,"$(S)" geometry.om inputs.om evaluate.om)
	cp phrases.om "$(O)/phrases.om"
	{ for f in tabular.om "$(S)" observe.om; do sed '/^fn /,$$d' "$$f"; done; \
	  for f in "$(S)" tabular.om observe.om; do sed -n '/^fn /,$$p' "$$f"; done; \
	  cat decision.om; } > "$(O)/ranklog.om"
	{ for f in ../pick.om ../frontier/recall.om remember.om; do sed '/^fn /,$$d' "$$f"; done; \
	  for f in ../pick.om ../frontier/recall.om; do sed -n '/^fn /,$$p' "$$f" | sed '/^fn main /,$$d'; done; \
	  sed -n '/^fn /,$$p' remember.om; } > "$(O)/remember.om"
	cd "$(O)"; sha256sum --quiet -c "$(CURDIR)/units.sha256"
	for name in $(NAMES); do \
	  $(T) "$(INSPECTOR)" scan --strict "$(O)/$$name.om"; \
	  $(T) "$(OMC)" < "$(O)/$$name.om" > "$(O)/$$name"; chmod +x "$(O)/$$name"; \
	done
	cd "$(O)"; sha256sum --quiet -c "$(CURDIR)/arm64.sha256"

proof: build
	$(call pin,f82d0e926b79bbbd3637d01c61d7e3464dbdd94f1900b74b78cfc57448889049,$(STORE))
	$(call pin,a660e71cdff2f96a90afdcac826ab643e9eb45d270e970b9facb5808020f60dc,$(KERNEL))
	$(call pin,19f238b06fd9d6576d110e97ccd912797d6137540ff8b9ccc0e64aabc6137e1b,$(ZINGA))
	$(call pin,c69fd6f2cda715a955c60bd6be8532b32a38533336e40ba89459e9f4aac902fb,../results/policy.omev2)
	cat $(R)/design.tsv $(R)/reverse.tsv > "$(O)/combined"
	rc=0; $(T) "$(O)/ranklog" < "$(O)/combined" > "$(O)/report" || rc=$$?; test $$rc = 76
	cmp "$(O)/report" $(R)/report.tsv
	$(T) "$(O)/ranklog" --proof < "$(O)/combined" > "$(O)/Rank.evp"
	cmp "$(O)/Rank.evp" $(R)/Rank.evp
	$(T) "$(STORE)" author "$(O)/Rank.evp" "$(O)/Rank.omev2" ../results/policy.omev2
	cmp "$(O)/Rank.omev2" $(R)/Rank.omev2
	$(T) "$(KERNEL)" --verify-v2 "$(O)/Rank.omev2" --no-axioms --require-root $(ROOT)
	$(T) $(BOX) --proc /proc --dev /dev --ro-bind "$(ZINGA)" /zinga --ro-bind "$(KERNEL)" /kernel --ro-bind "$(O)/Rank.omev2" /proof -- /zinga verify-proofs /kernel /proof $(ROOT)
	sed '1s/(Count.plus 5 /(Count.plus 6 /' "$(O)/Rank.evp" > "$(O)/norm.evp"
	sed '/slack3c0 /s/(Count.plus 6 /(Count.plus 0 /' "$(O)/Rank.evp" > "$(O)/gain.evp"
	sed '/slack4c0 /s/(Count.plus 1 /(Count.plus 6 /' "$(O)/Rank.evp" > "$(O)/retention.evp"
	sed '/slack7c0 /s/(Count.plus 0 /(Count.plus 9 /' "$(O)/Rank.evp" > "$(O)/residual.evp"
	for m in norm gain retention residual; do \
	  $(T) "$(STORE)" author "$(O)/$$m.evp" "$(O)/$$m.bad" ../results/policy.omev2; \
	  rc=0; $(T) "$(KERNEL)" --verify-v2 "$(O)/$$m.bad" --no-axioms || rc=$$?; test $$rc = 76; \
	done
	@echo RANK_PROOF_PASS

check: proof memory-test
	$(T) "$(O)/phrases" | cmp - $(R)/phrases.tsv
	$(T) "$(O)/ranks" T
	rc=0; $(T) "$(O)/ranks" X || rc=$$?; test $$rc = 78
	rc=0; $(T) "$(O)/ranks" Y || rc=$$?; test $$rc = 79
	rc=0; $(T) "$(O)/dimension" extra || rc=$$?; test $$rc = 64
	rc=0; $(T) "$(O)/recheck" T </dev/null || rc=$$?; test $$rc = 65
	sed '1s/low_micros/foo_micros/' "$(O)/combined" > "$(O)/header"
	sed 's/all_bytes_equal=1/all_bytes_equal=0/' "$(O)/combined" > "$(O)/undo"
	sed 's/4e350e3c8b8ccb74/4e350e3c8b8ccb75/' "$(O)/combined" > "$(O)/payload"
	sed 's/1503549317229945/2503549317229945/' "$(O)/combined" > "$(O)/radius"
	sed 's/^row\t128\t/row\t129\t/' "$(O)/combined" > "$(O)/order"
	sed 's/^totals\t5\t96\t/totals\t5\t95\t/' "$(O)/combined" > "$(O)/count"
	sed 's/promotions=0/promotions=1/' "$(O)/combined" > "$(O)/promote"
	head -c 256 "$(O)/combined" > "$(O)/short"
	cat "$(O)/combined" $(R)/reverse.tsv > "$(O)/extra"
	for m in header undo payload radius order count promote short extra; do \
	  rc=0; $(T) "$(O)/ranklog" --proof < "$(O)/$$m" > "$(O)/false" || rc=$$?; \
	  test $$rc = 65; test ! -s "$(O)/false"; \
	done
	@echo RANK_CHECK_PASS

compatibility: check
	$(call pin,34d611ca0415eab1728d3234911d90e74af17ba9ab0c581d559f48274d7ca6d3,$(ALT))
	for name in $(NAMES); do \
	  $(T) "$(ALT)" < "$(O)/$$name.om" > "$(O)/$$name.old"; chmod +x "$(O)/$$name.old"; \
	done
	cd "$(O)"; sha256sum --quiet -c "$(CURDIR)/compat.sha256"
	$(T) "$(O)/phrases.old" | cmp - $(R)/phrases.tsv
	$(T) "$(O)/ranks.old" T
	$(T) "$(O)/ranklog.old" --proof < "$(O)/combined" | cmp - $(R)/Rank.evp
	rc=0; $(T) "$(O)/remember.old" < "$(O)/sample" || rc=$$?; test $$rc = 76
	@echo RANK_COMPATIBILITY_PASS

theory: build
	$(T) lean -DwarningAsError=true Rank.lean > "$(O)/axioms"
	cmp "$(O)/axioms" "$(R)/Lean.txt"
	sed '/^end RankOne$$/d' Rank.lean > "$(O)/False.lean"
	cat refuted.lean.in >> "$(O)/False.lean"
	echo 'end RankOne' >> "$(O)/False.lean"
	rc=0; $(T) lean "$(O)/False.lean" > "$(O)/refuted" 2>&1 || rc=$$?; test $$rc = 1
	test "$$(grep -c 'is false' "$(O)/refuted")" = 6
	@echo RANK_THEORY_PASS

geometry: build
	test "$$(git -C "$(MATHLIB)/.lake/packages/mathlib" rev-parse HEAD)" = fc4f59e577feb1a4956671bc04ac18aaaf8cd842
	cd "$(MATHLIB)"; $(T) lake env lean -j1 -DwarningAsError=true "$(CURDIR)/Geometry.lean" > "$(O)/geometry"
	cmp "$(O)/geometry" "$(R)/Geometry.txt"
	@echo RANK_GEOMETRY_THEORY_PASS

include replay.mk
