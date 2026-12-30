# .pac script commands — Fate/tiger colosseum Upper

Generated from `tools/pac_opcodes.json`: names from the command registration tables of Upper's
`EBOOT.BIN`, argument layouts from the operand reads in each handler (helper at `0x08855ECC`,
strings at `0x088561F4`). Argument codes: `t4` typed operand, `r4`/`r2`/`r1` raw value, `s` inline
string, `L` string at the offset given by the previous raw argument. Marker: `25 GG OO 00`.

Compared with the first game: groups 0–3 are unchanged (commands only added at the end of 1 and 2);
group 4 has `setStruggleJointlyPersonality` inserted at 0x20, which shifts the following commands;
group 5 has `addNpcEx` inserted at 0x03; group 6 (Extra menus) is new; `createAttackInfo` takes 15
arguments (13 before) and `setCounterbalanceTiming` 10 (9 before).

## Group 0 — core

| Op | Command | Arguments | Handler | vs first game |
|---|---|---|---|---|
| 01 | `cmd_end` | — | 0x08856454 |  |
| 02 | `cmd_jmp` | r4 | 0x0885650c |  |
| 03 | `cmd_call` | r4 | 0x08856574 |  |
| 04 | `cmd_result` | t4 | 0x088565e4 |  |
| 05 | `cmd_resJmp` | t4 r4 | 0x0885664c |  |
| 06 | `cmd_resCall` | t4 r4 | 0x088566fc |  |
| 07 | `cmd_mov` | t4 t4 | 0x088567b4 |  |
| 08 | `cmd_add` | t4 t4 | 0x088568c4 |  |
| 09 | `cmd_sub` | t4 t4 | 0x08856a90 |  |
| 0A | `cmd_mul` | t4 t4 | 0x08856bb0 |  |
| 0B | `cmd_div` | t4 t4 | 0x08856cd4 |  |
| 0C | `cmd_inc` | t4 | 0x08856df8 |  |
| 0D | `cmd_dec` | t4 | 0x08856ea4 |  |
| 0E | `cmd_loop` | t4 r4 | 0x08856f50 |  |
| 0F | `cmd_waitFrame` | t4 | 0x08856fd0 |  |
| 10 | `cmd_waitTime` | t4 | 0x08857090 |  |
| 11 | `cmd_rand` | t4 t4 | 0x08857190 |  |
| 12 | `cmd_iand` | t4 t4 | 0x08857228 |  |
| 13 | `cmd_ior` | t4 t4 | 0x08857298 |  |
| 14 | `cmd_ixor` | t4 t4 | 0x08857308 |  |
| 15 | `cmd_ifEQ` | t4 t4 r4 | 0x08857378 |  |
| 16 | `cmd_ifNE` | t4 t4 r4 | 0x088574bc |  |
| 17 | `cmd_ifLSE` | t4 t4 r4 | 0x0885762c |  |
| 18 | `cmd_ifLBE` | t4 t4 r4 | 0x088577a0 |  |
| 19 | `cmd_ifLS` | t4 t4 r4 | 0x08857914 |  |
| 1A | `cmd_ifLB` | t4 t4 r4 | 0x08857a88 |  |
| 1B | `cmd_ifAND` | t4 t4 r4 | 0x08857bfc |  |
| 1C | `cmd_ifOR` | t4 t4 r4 | 0x08857cd0 |  |
| 1D | `cmd_ifCallEQ` | t4 t4 r4 | 0x08857da4 |  |
| 1E | `cmd_ifCallNE` | t4 t4 r4 | 0x08857ef8 |  |
| 1F | `cmd_ifCallLSE` | t4 t4 r4 | 0x08858078 |  |
| 20 | `cmd_ifCallLBE` | t4 t4 r4 | 0x088581fc |  |
| 21 | `cmd_ifCallLS` | t4 t4 r4 | 0x08858380 |  |
| 22 | `cmd_ifCallLB` | t4 t4 r4 | 0x08858504 |  |
| 23 | `cmd_ifCallAND` | t4 t4 r4 | 0x08858688 |  |
| 24 | `cmd_ifCallOR` | t4 t4 r4 | 0x08858764 |  |
| 25 | `cmd_flgSet` | r1 r4 | 0x08858840 |  |
| 26 | `cmd_flgClr` | r1 r4 | 0x08858908 |  |
| 27 | `cmd_flgSetId` | t4 | 0x088589d4 |  |
| 28 | `cmd_flgClrId` | t4 | 0x08858a54 |  |
| 29 | `cmd_flgMov` | r4 r4 | 0x08858ad8 |  |
| 2A | `cmd_flgAND` | r4 r1 r4 | 0x08858bec |  |
| 2B | `cmd_flgOR` | r4 r1 r4 | 0x08858cf8 |  |
| 2C | `cmd_flgZERO` | r4 r1 r4 | 0x08858e08 |  |
| 2D | `cmd_inxJmp` | t4 r4 | 0x08858f18 |  |
| 2E | `cmd_stkDec` | — | 0x08858f90 |  |
| 2F | `cmd_stkClr` | — | 0x08858ff0 |  |
| 30 | `cmd_break` | t4 s | 0x08859034 |  |
| 31 | `cmd_string` | s | 0x08859080 |  |
| 32 | `cmd_print` | s t4 | 0x088590b8 |  |
| 33 | `cmd_textOut` | t4 | 0x0885911c |  |
| 34 | `cmd_setSleep` | t4 | 0x08859168 |  |
| 35 | `cmd_sinf` | t4 t4 | 0x088591b8 |  |
| 36 | `cmd_cosf` | t4 t4 | 0x08859264 |  |
| 37 | `cmd_abs` | t4 t4 | 0x08859310 |  |
| 38 | `cmd_setLabelId` | t4 r4 | 0x088593e8 |  |
| 39 | `cmd_callLabelId` | t4 | 0x088594b4 |  |
| 3A | `cmd_jmpLabelId` | t4 | 0x08859458 |  |
| 3B | `cmd_mod` | t4 t4 | 0x088569e4 |  |
| 3C | `cmd_memset` | t4 t4 t4 | 0x08859530 |  |
| 3D | `cmd_memcpy` | t4 t4 t4 | 0x08859688 |  |
| 3E | `cmd_flgMemcpy` | t4 t4 t4 | 0x0885971c |  |
| 3F | `cmd_stringEnable` | t4 | 0x08859844 |  |

## Group 1 — message

| Op | Command | Arguments | Handler | vs first game |
|---|---|---|---|---|
| 01 | `setCurrentWindow` | t4 | 0x08859dbc |  |
| 02 | `setWindowPosition` | t4 t4 | 0x08859e20 |  |
| 03 | `setWindowName` | s t4 t4 t4 t4 t4 | 0x08859ea8 |  |
| 04 | `setWindowNameLabel` | r4 L t4 t4 t4 t4 t4 | 0x08859fc8 |  |
| 05 | `setTextOffset` | t4 t4 | 0x0885a12c |  |
| 06 | `showWindow` | t4 | 0x0885a1b4 |  |
| 07 | `setFontScale` | t4 t4 | 0x0885a33c |  |
| 08 | `setFontColor` | t4 | 0x0885a3d8 |  |
| 09 | `waitMessage` | t4 | 0x0885a504 |  |
| 0A | `setWindowZ` | t4 | 0x0885a5c4 |  |
| 0B | `waitPause` | — | 0x0885a628 |  |
| 0C | `showPuaseSymbol` | — | 0x0885a7cc |  |
| 0D | `setMessage` | s | 0x0885a7d8 |  |
| 0E | `setMessageLabel` | r4 L | 0x0885a830 |  |
| 0F | `clearMessage` | — | 0x0885a9a0 |  |
| 10 | `loadWindowModel` | t4 t4 | 0x0885af54 |  |
| 11 | `setWindowMotion` | t4 t4 | 0x0885b0b4 |  |
| 12 | `enableMotionLoop` | t4 | 0x0885b144 |  |
| 13 | `playVoice` | t4 | 0x0885b720 |  |
| 14 | `loadVoice` | t4 | 0x0885b92c |  |
| 15 | `clearVoice` | — | 0x0885b984 |  |
| 16 | `waitVoice` | t4 | 0x0885b874 |  |
| 17 | `playBGM` | t4 | 0x0885ba44 |  |
| 18 | `loadBGM` | t4 | 0x0885bbcc |  |
| 19 | `clearBGM` | — | 0x0885bc24 |  |
| 1A | `releaseCache` | — | 0x0885bf40 |  |
| 1B | `waitWindowModel` | t4 | 0x0885afd0 |  |
| 1C | `clearWindowModel` | t4 | 0x0885b05c |  |
| 1D | `fadeMasterVolume` | t4 t4 | 0x0885bdcc |  |
| 1E | `fadeBGMVolume` | t4 t4 | 0x0885be48 |  |
| 1F | `fadeVoiceVolume` | t4 t4 | 0x0885bec4 |  |
| 20 | `moveWindow` | t4 t4 t4 | 0x0885a9dc |  |
| 21 | `stopBGM` | — | 0x0885bcb0 |  |
| 22 | `waitBGMVolume` | t4 | 0x0885bce4 |  |
| 23 | `setFontCharacterSeparation` | t4 | 0x0885a43c |  |
| 24 | `setFontInterlinearSpace` | t4 | 0x0885a4a0 |  |
| 25 | `setWindowModelColor` | t4 t4 | 0x0885b1dc |  |
| 26 | `setWindowModelColorAnimation` | t4 t4 t4 | 0x0885b26c |  |
| 27 | `waitWindowModelColorAnimation` | — | 0x0885b30c |  |
| 28 | `setMoveWindow` | t4 t4 t4 t4 | 0x0885aaac |  |
| 29 | `waitMoveWindow` | t4 | 0x0885ae94 |  |
| 2A | `waitAllMoveWindow` | — | 0x0885af18 |  |
| 2B | `setWindowScale` | t4 | 0x0885b6bc |  |
| 2C | `isShowWindow` | t4 | 0x0885a234 |  |
| 2D | `hideWindows` | t4 | 0x0885a29c |  |
| 2E | `revertHideWindows` | — | 0x0885a300 |  |
| 2F | `playSE` | t4 t4 t4 t4 | 0x0885bfcc |  |
| 30 | `loadSE` | t4 | 0x0885bf74 |  |
| 31 | `clearSE` | — | 0x0885c1f8 |  |
| 32 | `waitSEAll` | — | 0x0885c0ec |  |
| 33 | `waitSE` | t4 | 0x0885c164 |  |
| 34 | `getLastPlaySEVoiceChannel` | t4 | 0x0885c2b8 |  |
| 35 | `stopSEAll` | — | 0x0885c314 |  |
| 36 | `stopSE` | t4 | 0x0885c348 |  |
| 37 | `fadeSEVolume` | t4 t4 t4 | 0x0885c3a0 |  |
| 38 | `waitSEVolume` | t4 t4 | 0x0885c440 |  |
| 39 | `setTextSpeed` | t4 | 0x0885c574 |  |
| 3A | `waitPauseEx` | t4 t4 | 0x0885a66c |  |
| 3B | `setAutoPlay` | t4 t4 | 0x0885c5cc |  |
| 3C | `resetTimer` | — | 0x0885c684 |  |
| 3D | `waitTimer` | t4 | 0x0885c698 |  |
| 3E | `playVoiceEx` | t4 t4 | 0x0885b7b4 |  |
| 3F | `playBGMEx` | t4 t4 t4 | 0x0885badc |  |
| 40 | `setVoiceVolume` | t4 | 0x0885b9ec |  |
| 41 | `setBGMVolume` | t4 | 0x0885bd74 |  |
| 42 | `autoSave` | — | 0x0885c78c |  |
| 43 | `autoLoad` | — | 0x0885c7fc |  |
| 44 | `addOptionMenuItem` | s r4 t4 | 0x0885c86c |  |
| 45 | `setOptionMenuItem` | s r4 t4 t4 | 0x0885ca1c |  |
| 46 | `clearOptionMenu` | — | 0x0885caf4 |  |
| 47 | `enableOptionMenu` | t4 | 0x0885cb28 |  |
| 48 | `addMsgWindowItem` | s | 0x0885cb9c |  |
| 49 | `setMsgWindowItem` | s t4 | 0x0885cbec |  |
| 4A | `clearMsgWindow` | — | 0x0885cc54 |  |
| 4B | `enableMsgWindow` | t4 | 0x0885cc88 |  |
| 4C | `setOptionCancelLabel` | r4 | 0x0885ccfc |  |
| 4D | `setMsgWindowForm` | t4 t4 t4 t4 | 0x0885cd54 |  |
| 4E | `powerSaveOff` | t4 | 0x0885ce18 |  |
| 4F | `getOptionState` | t4 | 0x0885ce84 |  |
| 50 | `getTimer` | t4 | 0x0885c724 |  |
| 51 | `setCancelVoice` | t4 | 0x0885cf00 |  |
| 52 | `setMoveWindowEx` | t4 t4 t4 t4 t4 t4 | 0x0885ab70 | new |
| 53 | `setCurveMoveWindow` | t4 t4 t4 t4 t4 | 0x0885ac7c | new |
| 54 | `setWindowModelAlphaAnimation` | t4 t4 t4 | 0x0885b348 | new |
| 55 | `waitWindowModelAlphaAnimation` | — | 0x0885b4ac | new |
| 56 | `setWindowModelAlphaLoopAnimation` | t4 t4 t4 t4 | 0x0885b3e8 | new |
| 57 | `setWindowModelShake` | t4 t4 t4 t4 | 0x0885b4e8 | new |
| 58 | `waitWindowModelShake` | — | 0x0885b680 | new |
| 59 | `setCurveMoveWindowEx` | t4 t4 t4 t4 t4 t4 t4 | 0x0885ad64 | new |
| 5A | `addSelectOptionMenuItem` | s s s r4 r4 t4 | 0x0885c91c | new |
| 5B | `stopWindowModelShake` | t4 | 0x0885b5ac | new |
| 5C | `removeBGM` | t4 | 0x0885bc58 | new |
| 5D | `removeSE` | t4 | 0x0885c260 | new |
| 5E | `setSEVolume` | t4 t4 | 0x0885c4f8 | new |
| 5F | `shakeWindowModelChange` | t4 t4 | 0x0885b604 | new |
| 60 | `setPlayVoiceWindow` | t4 t4 | 0x0885cf68 | new |
| 61 | `getMoney` | t4 | 0x0885cff8 | new |
| 62 | `setMoney` | t4 | 0x0885d054 | new |
| 63 | `addMoney` | t4 | 0x0885d0ac | new |
| 64 | `getMoneyDigit` | t4 t4 | 0x0885d11c | new |
| 65 | `setMessageMoney` | t4 s | 0x0885a8d4 | new |

## Group 2 — menu

| Op | Command | Arguments | Handler | vs first game |
|---|---|---|---|---|
| 01 | `padDirect` | t4 | 0x08866290 |  |
| 02 | `padStand` | t4 | 0x08866304 |  |
| 03 | `padRepeat` | t4 | 0x08866378 |  |
| 04 | `registToMenu` | s r4 | 0x08866460 |  |
| 05 | `selectMenuItemCall` | t4 r4 | 0x088664c8 |  |
| 06 | `selectMenuItemJmp` | t4 r4 | 0x088664d0 |  |
| 07 | `memoryPrint` | — | 0x08866684 |  |
| 08 | `setMenuPos` | t4 t4 t4 | 0x088666b4 |  |
| 09 | `padRelease` | t4 | 0x088663ec |  |
| 0A | `cameraDebugMenu` | t4 t4 t4 r4 | 0x08866754 | new |

## Group 3 — GameSystemCommand

| Op | Command | Arguments | Handler | vs first game |
|---|---|---|---|---|
| 01 | `changeState` | t4 | 0x08867f44 |  |
| 02 | `getCharacterID` | t4 | 0x088680cc |  |
| 03 | `getCostumeID` | t4 | 0x08868144 |  |
| 04 | `playSystemSE` | t4 | 0x08868224 |  |
| 05 | `setCostumeID` | t4 | 0x088681bc |  |
| 06 | `setStageID` | t4 t4 | 0x0886827c |  |
| 07 | `getCharacterCount` | t4 | 0x08868380 |  |
| 08 | `getCharacterParam` | t4 t4 t4 t4 | 0x0886841c |  |
| 09 | `setWinner` | t4 | 0x088685a8 |  |
| 0A | `setRule` | t4 | 0x0886868c |  |
| 0B | `setPointLimit` | t4 | 0x088686ec |  |
| 0C | `setTimeLimit` | t4 | 0x0886874c |  |
| 0D | `getBattleMode` | t4 | 0x08868320 |  |
| 0E | `setVersusCharacter` | t4 t4 t4 | 0x088687ac |  |
| 0F | `setVersusRule` | t4 t4 | 0x08868890 |  |
| 10 | `setVersusRuleMessage` | s | 0x08868934 |  |
| 11 | `setVersusRuleMessageLabel` | r4 L | 0x0886898c |  |
| 12 | `setVersusStageID` | t4 t4 | 0x08868a30 |  |
| 13 | `setVersusClear` | — | 0x08868b40 |  |
| 14 | `setVersusPoint` | t4 | 0x08868ad8 |  |
| 15 | `getUserDifficulty` | t4 | 0x08868b7c |  |
| 16 | `doContinue` | t4 | 0x08868bec |  |
| 17 | `setBattleBgm` | t4 | 0x08868c5c |  |

## Group 4 — CharacterSetup

| Op | Command | Arguments | Handler | vs first game |
|---|---|---|---|---|
| 01 | `setAlpha` | t4 t4 | 0x0889468c |  |
| 02 | `setVoiceTiming` | t4 t4 t4 t4 | 0x08894878 |  |
| 03 | `setBlurEffectTiming` | t4 t4 t4 t4 t4 t4 t4 t4 t4 | 0x088949a8 |  |
| 04 | `setVirtualBoneId` | t4 t4 | 0x08894c14 |  |
| 05 | `getCostumeId` | t4 | 0x08894c90 |  |
| 06 | `createAttackInfo` | t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 | 0x08894ce8 | changed |
| 07 | `setAttackTiming` | t4 t4 t4 t4 t4 t4 | 0x08894f54 |  |
| 08 | `createGuardInfo` | t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 | 0x088950bc |  |
| 09 | `setGuardTiming` | t4 t4 t4 t4 t4 | 0x08895328 |  |
| 0A | `setSystemEffectTimingPlayFixCharacterPosition` | t4 t4 t4 t4 t4 t4 | 0x0889547c |  |
| 0B | `setSystemEffectTimingPlayCharacterPosition` | t4 t4 t4 t4 t4 t4 | 0x08895614 |  |
| 0C | `setSystemEffectTimingPlayFixCharacterBonePosition` | t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 | 0x088957ac |  |
| 0D | `setSystemEffectTimingPlayCharacterBonePosition` | t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 | 0x088959e4 |  |
| 0E | `setStatus` | t4 t4 t4 t4 t4 t4 t4 t4 | 0x08895c1c |  |
| 0F | `setCharacterEffectTimingPlayFixCharacterPosition` | t4 t4 t4 t4 t4 t4 | 0x08895e3c |  |
| 10 | `setCharacterEffectTimingPlayCharacterPosition` | t4 t4 t4 t4 t4 t4 | 0x08895fd4 |  |
| 11 | `setCharacterEffectTimingPlayFixCharacterBonePosition` | t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 | 0x0889616c |  |
| 12 | `setCharacterEffectTimingPlayCharacterBonePosition` | t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 | 0x088963a8 |  |
| 13 | `setSpeed` | t4 t4 t4 t4 | 0x08895d78 |  |
| 14 | `fire` | t4 t4 t4 t4 t4 | 0x088965e4 |  |
| 15 | `setCharacterTextureCrop` | t4 t4 t4 t4 t4 t4 t4 t4 | 0x0889673c |  |
| 16 | `createCharacterTextureCropLayer` | t4 | 0x088968f4 |  |
| 17 | `setShowStageTiming` | t4 t4 t4 t4 t4 t4 | 0x08896950 |  |
| 18 | `setSeTiming` | t4 t4 t4 t4 t4 | 0x0889470c |  |
| 19 | `setVirtualMaterialId` | t4 t4 | 0x08896b20 |  |
| 1A | `setCounterbalanceTiming` | t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 | 0x08896b9c | changed |
| 1B | `setBasePersonality` | r4 | 0x08896dc0 |  |
| 1C | `setRandomVoiceTiming` | t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 | 0x08896f28 |  |
| 1D | `lookAtMe` | t4 t4 t4 t4 | 0x0889717c |  |
| 1E | `directionCamera` | t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 | 0x088972ac |  |
| 1F | `setExtendPersonality` | r4 r4 | 0x08896e20 |  |
| 20 | `setStruggleJointlyPersonality` | r4 r4 | 0x08896ea4 | new |
| 21 | `setSeTimingOneShot` | t4 t4 t4 t4 | 0x08897760 |  |
| 22 | `setVoiceTimingOneShot` | t4 t4 t4 t4 | 0x088978ac |  |
| 23 | `setRandomVoiceTimingOneShot` | t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 | 0x088979e0 |  |
| 24 | `setDifficultyCorrectionValue` | t4 t4 t4 t4 t4 t4 | 0x08897c38 |  |
| 25 | `setSeTimingEx` | t4 t4 t4 t4 t4 t4 | 0x08897d44 |  |
| 26 | `setBehindCameraStatus` | t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 | 0x08897ec0 | new |
| 27 | `setLockOnDistance` | t4 t4 | 0x08898158 | new |
| 28 | `setKeenCompetition` | t4 t4 t4 t4 t4 t4 t4 t4 | 0x088981dc | new |
| 29 | `setStruggleJointly` | t4 t4 t4 t4 t4 | 0x08898344 | new |
| 2A | `setStruggleJointlySameCharacter` | t4 t4 t4 t4 t4 t4 | 0x08898434 | new |
| 2B | `setStruggleJointlyRadius` | t4 | 0x08898544 | new |
| 2C | `setStruggleJointlyDetectSe` | t4 | 0x0889859c | new |
| 2D | `setStruggleJointlyParameterRatio` | t4 t4 t4 | 0x088985f4 | new |
| 2E | `setChangeTimeing` | t4 t4 | 0x088980d8 | new |
| 2F | `setTigerCommandMantra` | t4 t4 t4 t4 t4 | 0x088986bc | new |
| 30 | `setCharacterActionInfo` | t4 t4 t4 t4 t4 t4 | 0x088987c0 | new |
| 31 | `setSharedRandomModelTextureCrop` | t4 t4 t4 t4 t4 t4 t4 t4 t4 | 0x08898954 | new |
| 32 | `setSharedRandomVoiceTiming` | t4 t4 t4 t4 t4 t4 t4 | 0x08898b2c | new |
| 33 | `setFadeEffectTiming` | t4 t4 t4 t4 t4 t4 t4 t4 | 0x08898cd0 | new |

## Group 5 — StageSetup

| Op | Command | Arguments | Handler | vs first game |
|---|---|---|---|---|
| 01 | `setAlpha` | t4 t4 | 0x08899f9c |  |
| 02 | `addNpc` | t4 t4 t4 t4 t4 | 0x0889a01c |  |
| 03 | `addNpcEx` | t4 t4 t4 t4 t4 t4 | 0x0889a29c | new |
| 04 | `setCharacterColor` | t4 | 0x0889a544 |  |
| 05 | `setItemAppearancePointCount` | t4 | 0x0889a59c |  |
| 06 | `setItemInfoCount` | t4 | 0x0889a5f8 |  |
| 07 | `setItemAppearancePoint` | t4 t4 t4 t4 t4 t4 | 0x0889a654 |  |
| 08 | `addItemInfo` | t4 t4 t4 | 0x0889a790 |  |
| 09 | `setMaxActiveItemCount` | t4 | 0x0889a834 |  |
| 0A | `addItemResource` | t4 t4 t4 t4 t4 t4 | 0x0889a890 |  |
| 0B | `setStageModelMotion` | t4 | 0x0889a9d0 |  |
| 0C | `setStageSubModelMotion` | t4 | 0x0889aa30 |  |
| 0D | `addInitilizePosition` | t4 t4 t4 t4 | 0x0889aa90 |  |
| 0E | `setMapNodeMax` | r4 r4 r4 r4 | 0x0889aba8 |  |
| 0F | `appendNode` | r4 r4 r4 r4 r4 r4 | 0x0889ac70 |  |
| 10 | `connectLink` | r4 r4 r4 | 0x0889ae3c |  |
| 11 | `getDayTime` | t4 | 0x0889afb8 |  |
| 12 | `addEvent` | r4 r4 r4 r4 r4 | 0x0889b020 |  |
| 13 | `addSphereEventSwitch` | r4 r4 r4 r4 r4 r4 r4 r4 | 0x0889b174 |  |
| 14 | `setItemAppearancePointOption` | t4 t4 t4 t4 t4 t4 | 0x0889b310 |  |
| 15 | `addCylinderEventSwitch` | r4 r4 r4 r4 r4 r4 r4 r4 r4 r4 r4 | 0x0889b420 |  |
| 16 | `addTimerEventSwitch` | r4 r4 r4 r4 | 0x0889b65c | new |
| 17 | `enableMetamorphose` | t4 | 0x0889b78c | new |

## Group 6 — Extra

| Op | Command | Arguments | Handler | vs first game |
|---|---|---|---|---|
| 01 | `characterNameSelecterItemInfo` | t4 t4 t4 | 0x0891c340 | new |
| 02 | `characterNameSelecterItemFlag` | t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 | 0x0891c3e4 | new |
| 03 | `faceViewer_setFaceItemInfo` | t4 t4 t4 t4 t4 s | 0x0891c628 | new |
| 04 | `faceViewer_setFaceItemFlag` | t4 t4 t4 t4 t4 t4 | 0x0891c754 | new |
| 05 | `faceViewer_setFaceItemImage` | t4 t4 t4 s s | 0x0891c894 | new |
| 06 | `setFlag` | t4 t4 | 0x0891c988 | new |
| 07 | `checkFlag` | t4 t4 | 0x0891ca08 | new |
| 08 | `registerFixResource` | t4 t4 t4 s | 0x0891ca8c | new |
| 09 | `createDrawInfo` | t4 | 0x0891cb58 | new |
| 0A | `setupDrawInfo` | t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 t4 | 0x0891cbf4 | new |
| 0B | `registerDrawInfo` | t4 | 0x0891ce00 | new |
| 0C | `sePlayer_setSEItemInfo` | t4 t4 t4 t4 s s | 0x0891cea4 | new |
| 0D | `sePlayer_setSEItemFlag` | t4 t4 t4 t4 t4 t4 | 0x0891cfbc | new |
| 0E | `sePlayer_getSEItemCount` | t4 t4 t4 | 0x0891d0fc | new |
| 0F | `sePlayer_getSESheetCount` | t4 t4 | 0x0891d1d0 | new |
| 10 | `bgmPlayer_setBGMItemInfo` | t4 t4 t4 t4 s s | 0x0891d280 | new |
| 11 | `bgmPlayer_setBGMItemFlag` | t4 t4 t4 t4 t4 | 0x0891d398 | new |
| 12 | `eventViewer_setItemInfo` | t4 t4 t4 s s | 0x0891d4b4 | new |
| 13 | `eventViewer_setItemFlag` | t4 t4 t4 t4 t4 | 0x0891d5a8 | new |
| 14 | `eventViewer_setItemImage` | t4 t4 s s | 0x0891d6c4 | new |
| 15 | `characterViewer_setItemInfo` | t4 t4 t4 s s | 0x0891d794 | new |
| 16 | `characterViewer_setItemFlag` | t4 t4 t4 t4 t4 | 0x0891d888 | new |
| 17 | `characterViewer_setItemImage` | t4 t4 s s | 0x0891d9a4 | new |
| 18 | `scenarioPlayer_setSheetInfo` | t4 t4 t4 t4 t4 t4 | 0x0891da74 | new |
| 19 | `scenarioPlayer_setEpisodeInfo` | t4 t4 t4 t4 | 0x0891dbe0 | new |
| 1A | `scenarioPlayer_setSheetFlag` | t4 t4 t4 t4 t4 | 0x0891dcfc | new |
| 1B | `scenarioPlayer_setOP` | t4 t4 | 0x0891de3c | new |
