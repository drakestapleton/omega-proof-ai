# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
# Offline transcript verification and isolated owner-local remeasurement.
# Archived CPU receipt verified below by the theory and replay targets.
# lean_version: 4.36.0
# sorry_count: 0
# native_decide_count: 0
# axioms: [propext, Classical.choice, Quot.sound]
# broken_model_controls: 5/5 refuted (REFUTED_AS_EXPECTED)
# gpu_verdict: NOT_RUN
SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
.NOTPARALLEL:
.DELETE_ON_ERROR:
OMC ?= $(HOME)/.local/bin/omc
ALT ?= $(HOME)/.local/bin/omc-6c562dd1
INSPECTOR ?= $(HOME)/.local/bin/omega-inspector
LOOM ?= $(HOME)/workspace/omega-loom
MV ?= $(HOME)/omega-mv
HELIX ?= $(HOME)/workspace/omega-helix/build/ollm-loom
KERNEL ?= $(HOME)/.local/bin/evidentia_kernel_v2
STORE ?= $(HOME)/.local/bin/evidentia_store
ZINGA ?= $(HOME)/workspace/bazinga/bin/zinga
GEN3 ?= $(HOME)/work/omega_principia_1/rung1/gen3_156m
CK := $(GEN3)/sft_v2/ck/sft_best.ck
PARENT ?= $(HOME)/.local/share/omega-loom/strands/gb156m
MVGIT ?= $(HOME)/git/omega-mv.git
PGIT ?= $(HOME)/git/omega-principia.git
M := 265c3724a444aeba7fd9e8ae126f7799fa186ebb
P := c1adb2a56b4137a9c8d64fa1da12eadefa99d1a1
OUT ?= $(CURDIR)/build
O := $(OUT)
D := $(LOOM)/src/loom_discover.om
B := $(MV)/seed/ng/om4/artisan_breaker.om
A := $(LOOM)/docs/evidence/artisan-a9/sealed_bounds_a9.tsv
T := timeout -k 10 120
BOX := env -i PATH=/usr/bin:/bin bwrap --unshare-all --new-session --die-with-parent
pin = printf '%s  %s\n' '$(1)' '$(2)' | sha256sum --quiet -c -
literal = $(shell sed -n 's/^text $(1) *"\(.*\)"$$/\1/p' "$(D)")
PATHGB = $(patsubst %/sci_physics.sp2,%,$(call literal,p_gb_s0))
ROOT := c92bcde1eb63514c3fe97579479686959708f2c5e1ec76df5b047fc5bc186587
TRACE := ed68a960562e1c5276769e3c2fa16033d3bf68f16ad252ef67c4c06d23c90997
R := results
JOBS ?= 1
.PHONY: build check select pack compatibility controls prepare replay

build:
	test -n "$(filter /%,$(O))"
	mkdir -m 700 -p "$(O)"
	test -z "$$(find "$(O)" -mindepth 1 -maxdepth 1 -print -quit)"
	$(call pin,6ac2b1e7bd9b37f8800a0199960f9cb8170707d9fc58f51f3f00125a2d070173,$(OMC))
	# The plan ends before the dated audit note. Check both the original and the full file.
	head -c 2180 PLAN.md > "$(O)/frozen-plan.md"
	$(call pin,4478cbee44c853d0e082ae3abd07646d28f02be1f34d0937b068fcd3b9792930,$(O)/frozen-plan.md)
	for i in score select; do \
	  $(T) "$(INSPECTOR)" scan --strict $$i.om; \
	  $(T) "$(OMC)" < "$$i.om" > "$(O)/$$i"; chmod +x "$(O)/$$i"; \
	done
	$(call pin,98e4020c0e01b3b78922bb31a958cb204f338e0637c8ed85a75ebb593b3b1227,$(O)/select)
	$(call pin,89e36afb8688685b5d5ce0e865830969007a5a32ed98e536d06b603f0a4e55d1,$(O)/score)

check: build
	sha256sum --quiet -c SHA256SUMS.txt
	$(call pin,f82d0e926b79bbbd3637d01c61d7e3464dbdd94f1900b74b78cfc57448889049,$(STORE))
	$(call pin,a660e71cdff2f96a90afdcac826ab643e9eb45d270e970b9facb5808020f60dc,$(KERNEL))
	$(call pin,19f238b06fd9d6576d110e97ccd912797d6137540ff8b9ccc0e64aabc6137e1b,$(ZINGA))
	$(call pin,c69fd6f2cda715a955c60bd6be8532b32a38533336e40ba89459e9f4aac902fb,../results/policy.omev2)
	$(call pin,4af73f079b630c000d381145c986862885fc6bad30d6361e5587e0f8f071bbc6,../results/a9.tsv)
	$(call pin,3a801fcce1437f444e1e589bd8def7439c92a3df07460feb2e61ccc575def23d,$(R)/admissions.tsv)
	$(call pin,058933b6a66140c7f961c749f637659767405f0be46dbe15ec1db2eb422c415b,$(R)/projections.tsv)
	$(call pin,$(TRACE),$(R)/transfer.txt)
	rc=0; $(T) "$(O)/score" < "$(R)/transfer.txt" > "$(O)/score.tsv" || rc=$$?; test $$rc = 76
	cmp "$(O)/score.tsv" "$(R)/score.tsv"
	$(T) "$(O)/score" --proof < "$(R)/transfer.txt" > "$(O)/Transfer.evp"
	cmp "$(O)/Transfer.evp" "$(R)/Transfer.evp"
	$(T) "$(STORE)" author "$(O)/Transfer.evp" "$(O)/Transfer.omev2" ../results/policy.omev2
	cmp "$(O)/Transfer.omev2" "$(R)/Transfer.omev2"
	$(T) "$(KERNEL)" --verify-v2 "$(O)/Transfer.omev2" --no-axioms --require-root $(ROOT)
	$(T) $(BOX) --proc /proc --dev /dev --ro-bind "$(ZINGA)" /zinga --ro-bind "$(KERNEL)" /kernel --ro-bind "$(O)/Transfer.omev2" /proof -- /zinga verify-proofs /kernel /proof $(ROOT)
	sed '1s/ (Count.times 10 [0-9][0-9]*))/ (Count.times 10 9))/' "$(O)/Transfer.evp" > "$(O)/bad-carry.evp"
	sed 's/(Trial.patch b (Trial.patch b x y) x)/(Trial.patch b (Trial.patch b x y) y)/' "$(O)/Transfer.evp" > "$(O)/bad-undo.evp"
	sed 's/(Trial.admit a b c Switch.off)/(Trial.admit a b c Switch.on)/' "$(O)/Transfer.evp" > "$(O)/bad-admit.evp"
	for m in bad-carry bad-undo bad-admit; do \
	  ! cmp -s "$(O)/$$m.evp" "$(O)/Transfer.evp"; \
	  $(T) "$(STORE)" author "$(O)/$$m.evp" "$(O)/$$m" ../results/policy.omev2; \
	  rc=0; $(T) "$(KERNEL)" --verify-v2 "$(O)/$$m" --no-axioms || rc=$$?; test $$rc = 76; \
	done
	sed 's/^STRAND 0 6006/STRAND 0 6007/' $(R)/transfer.txt > "$(O)/rank"
	sed 's/6e997d0d9ed7f05a/6e997d0d9ed7f05b/' $(R)/transfer.txt > "$(O)/strand"
	sed 's/ 3ff0000000000000 1$$/ 0000000000000000 0/' $(R)/transfer.txt > "$(O)/weight"
	sed 's/ 512 / 511 /' $(R)/transfer.txt > "$(O)/count"
	sed '$$s/a9d96c203ddaad56/a9d96c203ddaad57/' $(R)/transfer.txt > "$(O)/unmount"
	sed '1,5d' $(R)/transfer.txt > "$(O)/missing"
	sed '1s/ 79 / 80 /' $(R)/transfer.txt > "$(O)/teacher"
	sed 's/ 2451311 2451311 / 2451311 2451310 /' $(R)/transfer.txt > "$(O)/ce"
	head -c 6000 $(R)/transfer.txt > "$(O)/short"
	cat $(R)/transfer.txt <(printf 'x') > "$(O)/suffix"
	for m in rank strand weight count unmount missing teacher ce short suffix; do \
	  rc=0; $(T) "$(O)/score" --proof < "$(O)/$$m" > "$(O)/false" || rc=$$?; test $$rc = 65; test ! -s "$(O)/false"; \
	done
	@echo TRANSFER_PUBLIC_PASS

.PHONY: theory
theory: build
	$(T) lean -DwarningAsError=true Transfer.lean > "$(O)/axioms"
	cmp "$(O)/axioms" "$(R)/Lean.txt"
	sed '/^end Transfer$$/d' Transfer.lean > "$(O)/False.lean"
	cat refuted.lean.in >> "$(O)/False.lean"
	echo 'end Transfer' >> "$(O)/False.lean"
	rc=0; $(T) lean "$(O)/False.lean" > "$(O)/refuted" 2>&1 || rc=$$?; test $$rc = 1
	test "$$(grep -c 'is false' "$(O)/refuted")" = 5
	@echo TRANSFER_THEORY_PASS

select: build
	$(call pin,3bbd80e7f101ebcd77bc397aafa52acfad163cd365df96a601037dc61d571a85,$(HELIX))
	$(call pin,4fd61161e6903eb75b0c0ba427b010ab5de4977e1a920be788366f811446c996,$(GEN3)/merges4096.bin)
	$(call pin,9e2ff5345b2ea5bf28d0a953dba5870f34ed97e3e46a51e0d179fac1215b3981,reference.sha256)
	mkdir -m700 "$(O)"/{sources,tokens,sel}
	git --git-dir="$(MVGIT)" show $(M):gpu/moe/emit_plan_moe.om > "$(O)/sources/1"
	git --git-dir="$(MVGIT)" show $(M):seed/ng/om4/artisan_breaker.om > "$(O)/sources/2"
	git --git-dir="$(MVGIT)" show $(M):docs/proofs/DatacenterGpuM6M12Law.lean > "$(O)/sources/3"
	git --git-dir="$(PGIT)" show $(P):proofs/TransferWindows.lean > "$(O)/sources/4"
	cd "$(O)"; sha256sum --quiet -c "$(CURDIR)/source.sha256"
	for i in 1 2 3 4; do \
	  $(T) $(BOX) --ro-bind "$(HELIX)" /helix --ro-bind "$(GEN3)/merges4096.bin" /merges \
	    --ro-bind "$(O)/sources/$$i" /s --bind "$(O)/tokens" /out -- /helix bpeenc /merges 4096 /s /out/$$i; \
	done
	cd "$(O)"; sha256sum --quiet -c "$(CURDIR)/tokens.sha256"
	cd "$(GEN3)"; sha256sum --quiet -c "$(CURDIR)/reference.sha256"; \
	  cut -c67- "$(CURDIR)/reference.sha256" | xargs cat | timeout -k 10 240 $(BOX) --ro-bind "$(O)/select" /select \
	    --bind "$(O)/sel" /out --ro-bind "$(O)/tokens" /out/tokens --chdir /out -- /select > "$(O)/sel/pick.tsv"
	cd "$(O)/sel"; sha256sum --quiet -c "$(CURDIR)/selection.sha256"
	cmp "$(O)/sel/pick.tsv" results/pick.tsv
	rc=0; $(T) $(BOX) --ro-bind "$(O)/select" /select --ro-bind "$(O)/tokens" /tokens -- /select \
	  < "$(O)/tokens/1" > "$(O)/overlap" || rc=$$?; test $$rc = 76

pack: build
	$(call pin,3b10fa8fbbe0904e8334ca92aae2da07f0cd4a23bcb3685599f42e26edcbe94b,$(D))
	$(call pin,906b49acdd88cadb481e1e9859aa21238c947102ddc5b58a11157229253a199b,$(B))
	$(call pin,e16b3ecf2f168ee970dfcaca68c19b044c99b8f764fbd1fad34f84eef5f35c65,$(A))
	$(call pin,a34f66ec56f7db4b0af12171c583941a28f19e2036f577d337e812b97234bf6c,$(CK))
	$(call pin,9665b9ed0e48faf76db1731a40655cecf17709f9b83fdeb4c207c9615f78c85e,strands.sha256)
	$(call pin,5c5940227c66f2b6f0ff6af582980fa77a06282e76f057b16e719d5fd7b95cb2,probes.sha256)
	cd "$(PARENT)"; sha256sum --quiet -c "$(CURDIR)/strands.sha256"
	cd "$(LOOM)"; sha256sum --quiet -c "$(CURDIR)/probes.sha256"
	sed '/^fn /,$$d' "$(D)" > "$(O)/project.om"
	sed '/^fn /,$$d' pack.om >> "$(O)/project.om"
	sed -n '/^fn /,$$p' "$(D)" | sed '/^fn main /,$$d' >> "$(O)/project.om"
	sed -n '/^fn /,$$p' pack.om >> "$(O)/project.om"
	$(call pin,9a718fbb09a2ac0cb95fcc4089bdb1a219304ca3b5acfa3bcab80a484b13e05d,$(O)/project.om)
	$(T) "$(INSPECTOR)" scan --strict "$(B)"
	$(T) "$(INSPECTOR)" scan --strict "$(O)/project.om"
	$(T) "$(OMC)" < "$(B)" > "$(O)/breaker"
	$(T) "$(OMC)" < "$(O)/project.om" > "$(O)/project"
	$(call pin,4ff951fc9be3b78d830a3d5f2350d05cc1227c450819b882f3abd43b140397a0,$(O)/breaker)
	$(call pin,86940b32855f897793a973232bf95a00e4e3262b704ffdd94546688d5a8893e6,$(O)/project)
	chmod +x "$(O)/project" "$(O)/breaker"
	$(call export-pair,project,packs)
	$(call pin,6e997d0d9ed7f05a3e5d9911c3f0499709c49405d4de13bfd68f667b390d8c09,$(O)/packs/6.sp2)
	$(call pin,b9e7028d7bff30ada831751c8e623b32b79cae4d7e1b2cce3cdee65017bcea6d,$(O)/packs/7.sp2)
	$(call pin,9ef0982601698c685d22ad1bba0f8c2dff6434aa05336bbe13c666276e9419f4,$(O)/packs/undo6.sp2)
	$(call pin,f5f71be3b1970834a9fee72b8314dbf5a62adf5338fbf3cbb5c31a0139a2060e,$(O)/packs/undo7.sp2)

define export-pair
	mkdir -m700 "$(O)/$(2)" "$(O)/$(2)/work"
	$(T) $(BOX) --dev /dev --ro-bind "$(O)/$(1)" /discover --ro-bind "$(O)/breaker" /breaker \
	  --ro-bind "$(LOOM)/fixtures/artisan_a3" /fixtures/artisan_a3 --ro-bind "$(A)" /bounds \
	  --ro-bind "$(CK)" "$(call literal,p_ck_gb)" --ro-bind "$(PARENT)" "$(PATHGB)" \
	  --bind "$(O)/$(2)" /output --chdir / -- /discover --scale gb156m --run /output/work /breaker /bounds \
	    /output/ledger.tsv /output/summary.tsv /output/winner.omar > "$(O)/$(2)/project.log"
	cmp "$(O)/$(2)/summary.tsv" ../results/a9.tsv
	cmp "$(O)/$(2)/winner.omar" "$(O)/$(2)/work/gb156m_cand_6.omar"
	tail -n2 "$(O)/$(2)/project.log" | cmp - results/projections.tsv
	cut -f1-8,10 "$(O)/$(2)/ledger.tsv" | cmp - results/admissions.tsv
endef

compatibility: pack
	$(call pin,34d611ca0415eab1728d3234911d90e74af17ba9ab0c581d559f48274d7ca6d3,$(ALT))
	patch --batch --fuzz=0 -o "$(O)/compat.om" "$(O)/project.om" < compat.patch
	$(call pin,fe0edabc7edc7af3962d1306306eb657e9d79e84f61b20418f4df4fa7ab230b3,$(O)/compat.om)
	$(T) "$(INSPECTOR)" scan --strict "$(O)/compat.om"
	$(T) "$(ALT)" < "$(O)/compat.om" > "$(O)/compat"
	$(call pin,b8bad87a66bba05dfe8291961260737133e265a9eb55010a4d69eace78df0739,$(O)/compat)
	chmod +x "$(O)/compat"
	$(call export-pair,compat,old)
	diff -r "$(O)/packs/work" "$(O)/old/work"
	for f in 6 7 undo6 undo7; do cmp "$(O)/packs/$$f.sp2" "$(O)/old/$$f.sp2"; done
	@echo TRANSFER_COMPAT_PASS

controls: select pack
	mkdir -m700 "$(O)/ctrl"
	for i in 6 7; do \
	  $(T) $(BOX) --ro-bind "$(HELIX)" /helix --ro-bind "$(CK)" /ck --bind "$(O)/ctrl" /out \
	    -- /helix spzero /ck /out/zero$$i.sp2 2 600$$i 64; \
	  cmp "$(O)/ctrl/zero$$i.sp2" "$(O)/packs/undo$$i.sp2"; \
	  cp "$(O)/packs/$$i.sp2" "$(O)/ctrl/bad$$i.sp2"; \
	  printf '\001' | dd of="$(O)/ctrl/bad$$i.sp2" bs=1 seek=80 conv=notrunc status=none; \
	  rc=0; $(T) $(BOX) --ro-bind "$(HELIX)" /helix --ro-bind "$(CK)" /ck \
	    --ro-bind "$(O)/sel/compiler.tok" /tok --ro-bind "$(O)/ctrl/bad$$i.sp2" /s \
	    -- /helix spchord /ck /tok 2 /s 1 > "$(O)/ctrl/bad$$i.log" || rc=$$?; \
	  test $$rc = 61; test ! -s "$(O)/ctrl/bad$$i.log"; \
	done
	@echo TRANSFER_CONTROLS_PASS

prepare: check controls
	@echo TRANSFER_PREPARED

replay: prepare
	test "$(JOBS)" = 1 -o "$(JOBS)" = 2
	mkdir -m700 "$(O)"/{first,six,seven,zero,after}
	for a in first active zero after; do \
	  $(MAKE) --no-print-directory -j$(JOBS) -f chords.mk "$$a" O="$(O)" PACKS="$(O)/packs" CK="$(CK)" HELIX="$(HELIX)"; \
	done
	for f in compiler runtime proof math; do cmp "$(O)/first/$$f.log" "$(O)/after/$$f.log"; done
	cat "$(O)"/{first,six,seven,zero,after}/{compiler,runtime,proof,math}.log > "$(O)/transfer.txt"
	cmp "$(O)/transfer.txt" "$(R)/transfer.txt"
	$(T) "$(O)/score" --proof < "$(O)/transfer.txt" | cmp - "$(R)/Transfer.evp"
	$(call pin,a34f66ec56f7db4b0af12171c583941a28f19e2036f577d337e812b97234bf6c,$(CK))
	@echo TRANSFER_REPLAY_PASS

include memory.mk
