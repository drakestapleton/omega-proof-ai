# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
# A hold only covers the archived decision. Check the exact panel, proof,
# and original artifacts before using it. No write mount for the reader.
MIND ?= $(HOME)/workspace/omega-mind4d
MAP ?= $(MIND)/data/mindmap.om4d2
OM4 := $(MIND)/build/om4d
MEMO = $(T) $(BOX) --ro-bind "$(O)/memo" /memo -- /memo $(ROOT)
.PHONY: memory-build memory-test snapshot feedback recall

memory-build: check
	$(call pin,fd1d13e4d94d871749bfa10a4323193c4fe185d24bdf061f97f29bf67ce98b98,$(OM4))
	$(call pin,2953dc8436e15fc8a3c151568973ef3890bf2cc066c21b33aaf2a23670c1da2b,context.txt)
	$(call pin,12f44a716478fdc8345d6d825b0fdd98a3e5d44f3da0fc3a545f89b29552becc,origin.tsv)
	$(call pin,3438fa014d40683b8b80b7949cdbb27ab7db699690faf45c1d4984c06820158d,hold.tsv)
	$(call pin,a4412fb45e513870566143898e51d3823867054c8d6a9ba7e356a944b1c05837,../pick.om)
	$(call pin,7728f635aef267e4c786ddb3cde7eca75e369fe39a5acffcf020fe29e0c46f82,../frontier/recall.om)
	$(call pin,9e2ff5345b2ea5bf28d0a953dba5870f34ed97e3e46a51e0d179fac1215b3981,reference.sha256)
	$(call pin,590c255d242c14be673719aa6e38bb679a4b24dad1337abe0ce833b5154fa8cf,selection.sha256)
	$(call pin,ef5c790833c7c43b1f42b0fcb0eb8d6341af2d2f4921bd9d1d68fadc7a63ccc9,source.sha256)
	$(call pin,e3877a15719595cd8c8f6cd8983f99690443033f0d239db36da61841820dc0f0,score.om)
	sed '/^fn /,$$d' ../pick.om > "$(O)/memo.om"
	sed '/^fn /,$$d' memo.om >> "$(O)/memo.om"
	sed -n '/^fn /,$$p' ../pick.om | sed '/^fn candidate /,$$d' >> "$(O)/memo.om"
	sed -n '/^fn rcString /,/^end$$/p' ../frontier/recall.om >> "$(O)/memo.om"
	sed -n '/^fn /,$$p' memo.om >> "$(O)/memo.om"
	$(call pin,394602ecf636c5afd3327fa605c55f7520faadb97dddf4393e274ea911b186ed,$(O)/memo.om)
	$(T) "$(INSPECTOR)" scan --strict "$(O)/memo.om"
	$(T) "$(OMC)" < "$(O)/memo.om" > "$(O)/memo"
	$(call pin,2982ef4b7c623902fd33ee3e460666c360bb7cd2e9fafccb30f9d9751e0261f7,$(O)/memo)
	chmod +x "$(O)/memo"
	rc=0; $(T) "$(O)/score" < "$(R)/transfer.txt" > "$(O)/decision" || rc=$$?; test $$rc = 76
	cmp "$(O)/decision" "$(R)/score.tsv"

memory-test: memory-build
	$(T) "$(OM4)" init2 "$(O)/sample"
	rc=0; $(MEMO) < "$(O)/sample" || rc=$$?; test $$rc = 75
	sed 's/indiv_pass_4=4/indiv_pass_4=3/' origin.tsv > "$(O)/wrong.tsv"
	cp "$(O)/sample" "$(O)/altered"
	$(T) "$(OM4)" ingest2 "$(O)/altered" "$(O)/wrong.tsv"
	rc=0; $(MEMO) < "$(O)/altered" || rc=$$?; test $$rc = 65
	$(T) "$(OM4)" ingest2 "$(O)/sample" origin.tsv
	$(T) "$(OM4)" verify "$(O)/sample"
	$(MEMO) < "$(O)/sample"
	head -n2 hold.tsv > "$(O)/detached.tsv"
	sed 's/OMEV02=/OTHER=/' hold.tsv > "$(O)/root.tsv"
	sed 's/depends-on\t1000/depends-on\t999/' hold.tsv > "$(O)/weak.tsv"
	sed 's/basis=code-proof|file:/basis=code-proof|file:other-/' hold.tsv > "$(O)/basis.tsv"
	for c in detached root weak basis; do \
	  cp "$(O)/sample" "$(O)/$$c.map"; \
	  $(T) "$(OM4)" ingest2 "$(O)/$$c.map" "$(O)/$$c.tsv"; \
	  $(T) "$(OM4)" verify "$(O)/$$c.map"; \
	  rc=0; $(MEMO) < "$(O)/$$c.map" > "$(O)/refusal" || rc=$$?; test $$rc = 65; test ! -s "$(O)/refusal"; \
	done
	$(T) "$(OM4)" ingest2 "$(O)/sample" hold.tsv
	$(T) "$(OM4)" verify "$(O)/sample"
	rc=0; $(MEMO) < "$(O)/sample" || rc=$$?; test $$rc = 76
	rc=0; head -c 300 "$(O)/sample" | $(MEMO) || rc=$$?; test $$rc = 65
	rc=0; "$(O)/memo" invalid < "$(O)/sample" || rc=$$?; test $$rc = 64
	@echo TRANSFER_MEMORY_TEST_PASS

# The prior private graph can include unrelated discoveries. Never publish it.
snapshot: memory-build
	$(call pin,a34f66ec56f7db4b0af12171c583941a28f19e2036f577d337e812b97234bf6c,$(CK))
	$(call pin,4fd61161e6903eb75b0c0ba427b010ab5de4977e1a920be788366f811446c996,$(GEN3)/merges4096.bin)
	$(call pin,3bbd80e7f101ebcd77bc397aafa52acfad163cd365df96a601037dc61d571a85,$(HELIX))
	$(call pin,3b10fa8fbbe0904e8334ca92aae2da07f0cd4a23bcb3685599f42e26edcbe94b,$(D))
	$(call pin,906b49acdd88cadb481e1e9859aa21238c947102ddc5b58a11157229253a199b,$(B))
	$(call pin,e16b3ecf2f168ee970dfcaca68c19b044c99b8f764fbd1fad34f84eef5f35c65,$(A))
	cd "$(PARENT)"; sha256sum --quiet -c "$(CURDIR)/strands.sha256"
	cd "$(LOOM)"; sha256sum --quiet -c "$(CURDIR)/probes.sha256"
	cd "$(GEN3)"; sha256sum --quiet -c "$(CURDIR)/reference.sha256"
	cp "$(MAP)" "$(O)/prior"
	chmod 400 "$(O)/prior"
	$(T) "$(OM4)" verify "$(O)/prior"
	cmp "$(O)/prior" "$(MAP)"

feedback: snapshot
	$(MEMO) < "$(O)/prior"
	cp "$(O)/prior" "$(O)/next"
	chmod 600 "$(O)/next"
	$(T) "$(OM4)" ingest2 "$(O)/next" hold.tsv
	$(T) "$(OM4)" verify "$(O)/next"
	rc=0; $(MEMO) < "$(O)/next" || rc=$$?; test $$rc = 76
	cp "$(O)/next" "$(O)/duplicate"
	$(T) "$(OM4)" ingest2 "$(O)/duplicate" hold.tsv
	cmp "$(O)/next" "$(O)/duplicate"
	cmp "$(O)/prior" "$(MAP)"
	chmod 400 "$(O)/next" "$(O)/duplicate"
	ln "$(O)/next" "$(O)/memory.om4d2"
	sha256sum "$(O)/prior" "$(O)/memory.om4d2"
	@echo TRANSFER_FEEDBACK_PASS

recall: snapshot
	rc=0; $(MEMO) < "$(O)/prior" || rc=$$?; test $$rc = 76
	test ! -e "$(O)/packs"; test ! -e "$(O)/sel"; test ! -e "$(O)/memory.om4d2"
	cmp "$(O)/prior" "$(MAP)"
	@echo TRANSFER_RECALL_PASS model_forwards=0 promotions=0
