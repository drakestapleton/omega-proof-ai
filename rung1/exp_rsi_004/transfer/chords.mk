# SPDX-License-Identifier: Apache-2.0 WITH LLVM-exception
# Isolated, fixed Helix forwards. At most two single-thread processes.
SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
.DELETE_ON_ERROR:
DOM := compiler runtime proof math
LOGS = $(addprefix $(O)/$(1)/,$(addsuffix .log,$(DOM)))
ARMS := first six seven zero after
BASE := --ro-bind "$(HELIX)" /helix --ro-bind "$(CK)" /ck
S6 := --ro-bind "$(PACKS)/6.sp2" /s6
S7 := --ro-bind "$(PACKS)/7.sp2" /s7
MOUNT.six := $(S6)
MOUNT.seven := $(S7)
MOUNT.zero := $(S6) $(S7)
WEIGHT.six := /s6 1
WEIGHT.seven := /s7 1
WEIGHT.zero := /s6 0 /s7 0
.PHONY: first active zero after
first: $(call LOGS,first)
active: $(call LOGS,six) $(call LOGS,seven)
zero: $(call LOGS,zero)
after: $(call LOGS,after)
define arm
$$(O)/$(1)/%.log:
	@test ! -e "$$@"
	timeout -k 10 480 env -i PATH=/usr/bin:/bin bwrap --unshare-all --new-session --die-with-parent $$(BASE) \
	  --ro-bind "$$(O)/sel/$$*.tok" /tok $$(MOUNT.$(1)) -- /helix spchord /ck /tok 2 $$(WEIGHT.$(1)) > "$$@"
	grep '^SPCHORD ' "$$@"
endef
$(foreach a,$(ARMS),$(eval $(call arm,$(a))))
