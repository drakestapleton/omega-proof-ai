# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
# Build, sandbox and compare. Selection, edits and grading are seeded Omega.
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
BASE := f9ff1ecb3b92405fda2d007c30fc7575058b252acd03589dc7110a8549db23b6
ROOT := 41eeae1ad759dd4b151b6b978db6006871af23055ad56a21ebffd590586c4f45
# The dependency is pinned before reading its record of the training host's paths.
bindpath = $(shell sed -n 's/^text $(1) "\(.*\)"$$/\1/p' "$(ENG)/conductor_recurse.om")
pin = printf '%s  %s\n' '$(1)' '$(2)' | sha256sum --quiet -c -
.PHONY: check build-tools proof inputs replay
check: build-tools proof
	$(T) "$(MIND)/build/om4d" init2 "$(OUT)/fixture"
	$(T) "$(MIND)/build/om4d" ingest2 "$(OUT)/fixture" tests/circuits.tsv
	$(T) "$(OUT)/pick" < "$(OUT)/fixture" | cmp - tests/row.txt
	cp "$(OUT)/fixture" "$(OUT)/badcrc"
	printf '\000' | dd of="$(OUT)/badcrc" bs=1 seek=96 conv=notrunc status=none
	rc=0; "$(OUT)/pick" < "$(OUT)/badcrc" > "$(OUT)/tampered" || rc=$$?; test "$$rc" = 65; test ! -s "$(OUT)/tampered"
	$(T) "$(MIND)/build/om4d" ingest2 "$(OUT)/fixture" tests/tie.tsv
	rc=0; "$(OUT)/pick" < "$(OUT)/fixture" > "$(OUT)/tie" || rc=$$?; test "$$rc" = 76; test ! -s "$(OUT)/tie"
	head -c 100 "$(OUT)/fixture" > "$(OUT)/short"
	rc=0; "$(OUT)/pick" < "$(OUT)/short" > "$(OUT)/bad" || rc=$$?; test "$$rc" = 65; test ! -s "$(OUT)/bad"
	rc=0; "$(OUT)/trial" 1179 || rc=$$?; test "$$rc" = 75
	@echo 'RSI004_CHECK_PASS'

build-tools:
	mkdir -p "$(OUT)"
	$(call pin,6ac2b1e7bd9b37f8800a0199960f9cb8170707d9fc58f51f3f00125a2d070173,$(OMC))
	$(call pin,f3a2e2f3a1585aa5b7f8f3dc76457c515f88b1108a1a66dfa563c8591203deaa,$(ENG)/conductor_recurse.om)
	$(call pin,1ee8525154e8bd3c08351f602010a69999828035f1f912d068550b1e5c516cc4,$(ENG)/replay_math.om)
	$(call pin,fd1d13e4d94d871749bfa10a4323193c4fe185d24bdf061f97f29bf67ce98b98,$(MIND)/build/om4d)
	sed '/^fn /,$$d' "$(ENG)/conductor_recurse.om" > "$(OUT)/trial.om"
	sed '/^fn /,$$d' trial.om >> "$(OUT)/trial.om"
	sed -n '/^fn /,$$p' "$(ENG)/conductor_recurse.om" | sed '/^fn main /,$$d' >> "$(OUT)/trial.om"
	cat "$(ENG)/replay_math.om" >> "$(OUT)/trial.om"
	sed -n '/^fn /,$$p' trial.om >> "$(OUT)/trial.om"
	$(T) "$(INSPECTOR)" scan --strict pick.om
	$(T) "$(INSPECTOR)" scan --strict "$(OUT)/trial.om"
	$(T) "$(OMC)" < pick.om > "$(OUT)/pick"
	$(T) "$(OMC)" < "$(OUT)/trial.om" > "$(OUT)/trial"
	chmod +x "$(OUT)/pick" "$(OUT)/trial"

proof:
	mkdir -p "$(OUT)"
	$(call pin,a660e71cdff2f96a90afdcac826ab643e9eb45d270e970b9facb5808020f60dc,$(KERNEL))
	$(call pin,19f238b06fd9d6576d110e97ccd912797d6137540ff8b9ccc0e64aabc6137e1b,$(ZINGA))
	$(T) "$(STORE)" author "$(EV)/specs/native/induction.evp" "$(OUT)/types"
	$(T) "$(STORE)" author "$(EV)/specs/native/arithmetic.evp" "$(OUT)/base" "$(OUT)/types"
	$(T) "$(KERNEL)" --verify-v2 "$(OUT)/base" --no-axioms --require-root $(BASE)
	$(T) "$(STORE)" author Policy.evp "$(OUT)/policy" "$(OUT)/base"
	cmp "$(OUT)/policy" results/policy.omev2
	$(T) "$(KERNEL)" --verify-v2 "$(OUT)/policy" --no-axioms --require-root $(ROOT)
	$(BOX) --proc /proc --dev /dev --ro-bind "$(ZINGA)" /zinga --ro-bind "$(KERNEL)" /kernel --ro-bind "$(OUT)/policy" /proof -- /zinga verify-proofs /kernel /proof $(ROOT)
	sed 's/(Count.plus 16 84)/(Count.plus 16 83)/' Policy.evp > "$(OUT)/less.evp"
	sed 's/(Trial.patch b (Trial.patch b x y) x)/(Trial.patch b (Trial.patch b x y) y)/' Policy.evp > "$(OUT)/lost.evp"
	for m in less lost; do $(T) "$(STORE)" author "$(OUT)/$$m.evp" "$(OUT)/$$m" "$(OUT)/base"; rc=0; $(T) "$(KERNEL)" --verify-v2 "$(OUT)/$$m" --no-axioms || rc=$$?; test "$$rc" = 76; done

inputs: build-tools
	$(call pin,2626836a250b98d1838e8e892f0a43829f043ee43379fe102a776a67e6e8d789,$(CONDUCTOR)/bin/substrate-lab)
	$(call pin,f9d54a025c6c8bbf80d95060726c781c0d273d049bb533269bd1b3a8f1dada3a,$(CK))
	$(call pin,11e29e0978f5d5544eeab45dd6e58885d69b02dc2b5eb1dc09919e49efe925b1,$(BPE))
	$(call pin,7c2834bb5e83d47bc20ca416b6120fc70e329094cceaad8bd54dbfd4bd6d5341,$(PARENT))
	mkdir -m 700 "$(OUT)/attempt"
	cp "$(MAP)" "$(OUT)/attempt/map"
	chmod 400 "$(OUT)/attempt/map"
	$(T) "$(MIND)/build/om4d" verify "$(OUT)/attempt/map"
	$(BOX) --ro-bind "$(OUT)/pick" /pick -- /pick < "$(OUT)/attempt/map" > "$(OUT)/attempt/row"

replay: proof inputs
	mkdir -m 700 "$(OUT)/attempt/artifacts"
	rc=0; $(BOX) --ro-bind "$(CK)" "$(call bindpath,p_ck1)" \
	  --ro-bind "$(BPE)" "$(call bindpath,p_bpe)" --ro-bind "$(PARENT)" "$(call bindpath,p_sp14)" \
	  --ro-bind "$(CONDUCTOR)/bin/substrate-lab" /run/bin/substrate-lab \
	  --ro-bind "$(OUT)/trial" /run/trial --bind "$(OUT)/attempt/artifacts" /run/build \
	  --chdir /run -- /run/trial "$$(cat "$(OUT)/attempt/row")" > "$(OUT)/trial.tsv" || rc=$$?; test "$$rc" = 76
	cmp "$(OUT)/trial.tsv" results/half.tsv
	cmp "$(OUT)/attempt/artifacts/reverted.sp" "$(PARENT)"
	$(call pin,37d733b7430a54cb5f6cd170309dc19f00c554707fabd512a54963abd3fbdfaf,$(OUT)/attempt/artifacts/replay1178.sp)
	sha256sum "$(OUT)/attempt/map" "$(OUT)/trial.tsv" "$(OUT)/attempt/artifacts/"*.sp
	@echo 'RSI004_REPRODUCED result=REJECTED promotions=0'

# Distinct OLLMSP02 controls. Neither an A8 admit nor a CE result here
# changes the OLLMSP01 trial decision. Use an isolated output directory.
LOOM ?= $(HOME)/workspace/omega-loom
MV ?= $(HOME)/omega-mv
HELIX ?= $(HOME)/workspace/omega-helix/build/ollm-loom
GEN3 ?= $(HOME)/work/omega_principia_1/rung1/gen3_156m/sft_v2
STRANDS ?= $(HOME)/.local/share/omega-loom/strands
OMAR := $(LOOM)/docs/evidence/artisan-a9
B := $(MV)/seed/ng/om4/artisan_breaker.om
D := $(LOOM)/src/loom_discover.om
literal = $(shell sed -n 's/^text $(1) *"\(.*\)"$$/\1/p' "$(D)")
GB := $(GEN3)/ck/sft_best.ck
VALID := $(GEN3)/tok/sft_val.tok
PATHGB = $(patsubst %/sci_physics.sp2,%,$(call literal,p_gb_s0))
TRIPLE = /s/sci_physics.sp2 0.375 /s/sci_math.sp2 0.375 /s/sci_verify.sp2 0.375
CHORDBOX = $(BOX) --ro-bind "$(HELIX)" /helix --ro-bind "$(GB)" /ck --ro-bind "$(VALID)" /tok --ro-bind "$(STRANDS)/gb156m" /s --ro-bind "$(STRANDS)/cpu15m/sci_verify.sp2" /wrong -- /helix spchord /ck /tok 1
.PHONY: neural a8 chord
neural:
	$(call pin,a34f66ec56f7db4b0af12171c583941a28f19e2036f577d337e812b97234bf6c,$(GB))
	$(call pin,73dfd6aae01d60df563f46d3d22f33f91965ec53616f9b71f11c6bc9fef9385f,$(STRANDS)/gb156m/sci_verify.sp2)
	$(call pin,05ec9529ccf4cc518283e79ee804b027090e243a4b91193e7861f2bb44de881f,$(STRANDS)/gb156m/sci_math.sp2)
	$(call pin,964533489ef293c4cb0d4ab5c45acf445621c70ac3ced654555e8149d8d56367,$(STRANDS)/gb156m/sci_physics.sp2)
	mkdir -p "$(OUT)"

a8: neural
	$(call pin,6ac2b1e7bd9b37f8800a0199960f9cb8170707d9fc58f51f3f00125a2d070173,$(OMC))
	$(call pin,3b10fa8fbbe0904e8334ca92aae2da07f0cd4a23bcb3685599f42e26edcbe94b,$(D))
	$(call pin,906b49acdd88cadb481e1e9859aa21238c947102ddc5b58a11157229253a199b,$(B))
	$(call pin,e16b3ecf2f168ee970dfcaca68c19b044c99b8f764fbd1fad34f84eef5f35c65,$(OMAR)/sealed_bounds_a9.tsv)
	$(T) "$(INSPECTOR)" scan --strict "$(D)"
	$(T) "$(INSPECTOR)" scan --strict "$(B)"
	$(T) "$(OMC)" < "$(D)" > "$(OUT)/discover"
	$(T) "$(OMC)" < "$(B)" > "$(OUT)/breaker"
	chmod +x "$(OUT)/discover" "$(OUT)/breaker"
	mkdir -m 700 "$(OUT)/a8" "$(OUT)/a8/work"
	$(BOX) --dev /dev --ro-bind "$(OUT)/discover" /discover --ro-bind "$(OUT)/breaker" /breaker \
	  --ro-bind "$(LOOM)/fixtures/artisan_a3" /fixtures/artisan_a3 --ro-bind "$(OMAR)/sealed_bounds_a9.tsv" /bounds \
	  --ro-bind "$(GB)" "$(call literal,p_ck_gb)" --ro-bind "$(STRANDS)/gb156m" "$(PATHGB)" \
	  --bind "$(OUT)/a8" /output --chdir / -- /discover --scale gb156m --run \
	  /output/work /breaker /bounds /output/ledger.tsv /output/summary.tsv /output/winner.omar
	cmp "$(OUT)/a8/summary.tsv" results/a9.tsv
	cmp "$(OUT)/a8/work/gb156m_cand_0.omar" results/chord.omar
	cmp "$(OUT)/a8/work/gb156m_cand_0_eval.tsv" results/chord.tsv
	rc=0; $(BOX) --dev /dev --ro-bind "$(OUT)/breaker" /breaker \
	  --ro-bind "$(OMAR)/sealed_bounds_a9.tsv" /bounds --ro-bind "$(CURDIR)/results" /results \
	  --bind "$(OUT)/a8" /output -- /breaker --eval-recipe /results/chord.omar /results/chord.tsv \
	  /bounds /output/chord-ledger.tsv > "$(OUT)/chord-rejection" || rc=$$?; test "$$rc" = 75
	grep -F 'REJECT_AGGREGATE_CHEAT' "$(OUT)/chord-rejection"
	$(call pin,f9e0e077aff38729721b9e2e5c3a2d5f490489c1f89b6435ef880e682a0b1c06,$(OUT)/a8/winner.omar)

chord: neural
	$(call pin,3bbd80e7f101ebcd77bc397aafa52acfad163cd365df96a601037dc61d571a85,$(HELIX))
	$(call pin,4124713b9fa504117713b4d2b36d3175e8b109ffab987048846e8738803f6158,$(VALID))
	$(CHORDBOX) $(TRIPLE) > "$(OUT)/spchord"
	cmp "$(OUT)/spchord" results/spchord.txt
	rc=0; $(CHORDBOX) /wrong 0.375 || rc=$$?; test "$$rc" = 62
