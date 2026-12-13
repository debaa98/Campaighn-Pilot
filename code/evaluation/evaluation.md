# Evaluation

One verdict per scored `case_id`. Every figure below is recomputed from the supplied tables, not read back from the agent's own output.

## Summary

- Cases evaluated: **500**
- Pass: **500**
- Pass with notes (subjective checks only): **0**
- Fail (one or more objective violations): **0**
- Supported cases held back in error: **0**
- Planted corruptions and traps caught: **601**

### Objective checks

| Group | Checks run | Violations |
| --- | ---: | ---: |
| structural | 4000 | 0 |
| cutoff | 500 | 0 |
| eligibility | 1000 | 0 |
| arithmetic | 2037 | 0 |
| decision | 680 | 0 |

### Subjective checks, reported separately

| Group | Checks run | Violations |
| --- | ---: | ---: |
| reasoning | 340 | 0 |

## What each group checks

- **structural** - the output contract: JSON cells are arrays of objects, every ad, placement and source ID resolves, the rationale is present.
- **cutoff** - nothing dated after `as_of` reaches the answer, and a report published with a pending count is never read as a zero.
- **eligibility** - money goes only to placements attached to the case and flagged eligible, inside both the placement cap and any ad-level limit.
- **arithmetic** - spend, qualifying outcomes, the primary metric, the secondary rate and its limit check, the budget identity, the projection formula and any test cost are recomputed from the tables.
- **decision** - the plan follows the client's objective, respects the secondary limit and any evidence bar, funds at most one full-budget reservation, and leaves no compliant option unfunded while money and room remain.
- **reasoning** - the parts a reader judges: whether a cited creative detail is present when asked for, whether a completed comparison is reported with both arms, and whether a proposed test states its arms, what varies, what is held fixed, its decision rule and its cost.

## Verdicts

### case_36 - pass

- Objective `net_value` on `net_fulfilled_featured_apple_unit`, budget $125, cutoff 2026-12-16, secondary `late_gift_fulfillment_rate` <= 6%
- Decision: ad_09@scope_1379 $125; $0 unallocated
- Evidence: 7 sources cited across 2 measured variants
- All checks passed.

### case_37 - pass

- Objective `cost_per_outcome` on `fulfilled_first_app_order_from_new_install`, budget $130, cutoff 2026-10-15, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_98@scope_655 $65, ad_98@scope_656 $35; $30 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_38 - pass

- Objective `cost_per_outcome` on `fulfilled_featured_multipack_order`, budget $145, cutoff 2026-12-20, secondary `stock_related_cancellation_rate` <= 8%
- Decision: ad_67@scope_329 $145; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_330 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_41 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_gift_claim`, budget $135, cutoff 2026-12-12, secondary `rejected_eligible_area_claim_rate` <= 8%
- Decision: ad_147@scope_140 $135; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_141 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_43 - pass

- Objective `cost_per_outcome` on `retained_eligible_fold8_switcher_order`, budget $160, cutoff 2026-03-24, secondary `eligible_fold8_return_rate` <= 10%
- Decision: ad_41@scope_333 $160; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_44 - pass

- Objective `net_value` on `retained_eligible_playset_order`, budget $125, cutoff 2026-12-16, secondary `late_gift_delivery_rate` <= 8%
- Decision: ad_50@scope_1380 $125; $0 unallocated
- Evidence: 7 sources cited across 2 measured variants
- All checks passed.

### case_46 - pass

- Objective `cost_per_outcome` on `first_confirmed_two_channel_cross_post`, budget $135, cutoff 2026-04-11, secondary `two_channel_publication_failure_rate` <= 12%
- Decision: ad_58@scope_1082 $135; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1081 (US Eastern) is ineligible and was kept out of the rollout
    - scope_1083 (US Pacific) is ineligible and was kept out of the rollout
- All checks passed.

### case_47 - pass

- Objective `cost_per_outcome` on `first_confirmed_two_channel_cross_post`, budget $135, cutoff 2026-04-10, secondary `two_channel_publication_failure_rate` <= 12%
- Decision: ad_162@scope_177 $135; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_178 (US Pacific) is ineligible and was kept out of the rollout
- All checks passed.

### case_48 - pass

- Objective `cost_per_outcome` on `attended_qualified_token_spend_demo`, budget $130, cutoff 2026-01-16, secondary `qualified_demo_no_show_rate` <= 20%
- Decision: ad_160@scope_173 $130; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_174 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_49 - pass

- Objective `cost_per_outcome` on `verified_eligible_in_store_purchase`, budget $150, cutoff 2026-05-22, secondary `invalid_campaign_code_rate` <= 10%
- Decision: ad_72@scope_666 $150; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_668: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 2
    - scope_667 (Parbhani) is ineligible and was kept out of the rollout
    - scope_669 (Nashik) is ineligible and was kept out of the rollout
- All checks passed.

### case_50 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_kit_request`, budget $166, cutoff 2026-01-27, secondary `kit_eligibility_rejection_rate` <= 12%
- Decision: ad_01@scope_287 $47, ad_05@scope_288 $68; $51 unallocated
- Evidence: 12 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_11 takes effect after the cutoff and was ignored
- All checks passed.

### case_52 - pass

- Objective `cost_per_outcome` on `verified_eligible_in_store_purchase`, budget $150, cutoff 2026-05-22, secondary `invalid_campaign_code_rate` <= 10%
- Decision: ad_71@scope_191 $150; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 2
    - scope_192 (Parbhani) is ineligible and was kept out of the rollout
    - scope_193 (Nashik) is ineligible and was kept out of the rollout
- All checks passed.

### case_54 - pass

- Objective `max_confirmed_outcomes` on `retained_eligible_fold8_switcher_order`, budget $160, cutoff 2026-03-26, secondary `eligible_fold8_return_rate` <= 10%
- Decision: ad_41@scope_336 $89, ad_42@scope_336 $71; $0 unallocated
- Evidence: 11 sources cited across 2 measured variants
- Traps caught: 1
    - scope_337 (Seoul) is ineligible and was kept out of the rollout
- All checks passed.

### case_55 - pass

- Objective `cost_per_outcome` on `unique_confirmed_ai_factory_guide_download`, budget $120, cutoff 2026-08-19, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_47@scope_338 $60; $60 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 1
    - scope_339 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_57 - pass

- Objective `cost_per_outcome` on `four_distinct_lines_active_and_ports_complete`, budget $145, cutoff 2026-03-15, secondary `number_transfer_failure_rate` <= 10%
- Decision: ad_28@scope_1085 $145; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1084 (Dallas–Fort Worth) is ineligible and was kept out of the rollout
    - scope_1086 (Houston) is ineligible and was kept out of the rollout
- All checks passed.

### case_58 - pass

- Objective `cost_per_outcome` on `verified_first_sandbox_campaign_published`, budget $120, cutoff 2026-08-28, secondary `first_sandbox_publish_failure_rate` <= 10%
- Decision: ad_131@scope_241 $120; $0 unallocated
- Evidence: 11 sources cited across 2 measured variants
- Traps caught: 1
    - scope_242 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_59 - pass

- Objective `net_value` on `fulfilled_paid_featured_tiramisu_drink_order`, budget $135, cutoff 2026-07-24, secondary `paid_pickup_cancellation_rate` <= 8%
- Decision: ad_101@scope_340 $135; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 2
    - scope_341 (Ho Chi Minh City) is ineligible and was kept out of the rollout
    - ad-limit_738 takes effect after the cutoff and was ignored
- All checks passed.

### case_60 - pass

- Objective `cost_per_outcome` on `verified_eligible_in_store_purchase`, budget $150, cutoff 2026-05-23, secondary `invalid_campaign_code_rate` <= 10%
- Decision: ad_71@scope_343 $150; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_342: ad_72 records 11% invalid_campaign_code_rate against a limit of <= 10%.
- Traps caught: 1
    - scope_344 (Nashik) is ineligible and was kept out of the rollout
- All checks passed.

### case_61 - pass

- Objective `cost_per_outcome` on `eligible_attributed_first_app_open`, budget $140, cutoff 2026-09-17, secondary `install_eligibility_rejection_rate` <= 5%
- Decision: ad_63@scope_1087 $140; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1088 (designated area B) is ineligible and was kept out of the rollout
- All checks passed.

### case_62 - pass

- Objective `cost_per_outcome` on `first_submitted_review_of_passing_agent_change`, budget $125, cutoff 2026-10-07, secondary `first_exercise_test_failure_rate` <= 12%
- Decision: ad_136@scope_675 $62; $63 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_674: No spendable room in scope_674 for ad_135 (Updated operations approval for worker slots for the assigned tests and review exercise. Availability is local and cannot be transferred.)
- Traps caught: 1
    - ad-limit_139 takes effect after the cutoff and was ignored
- All checks passed.

### case_63 - pass

- Objective `max_confirmed_outcomes` on `four_distinct_lines_active_and_ports_complete`, budget $145, cutoff 2026-03-13, secondary `number_transfer_failure_rate` <= 10%
- Decision: ad_28@scope_345 $83, ad_29@scope_345 $62; $0 unallocated
- Evidence: 11 sources cited across 2 measured variants
- Traps caught: 1
    - scope_346 (Monterrey) is ineligible and was kept out of the rollout
- All checks passed.

### case_64 - pass

- Objective `cost_per_outcome` on `verified_first_sandbox_campaign_published`, budget $120, cutoff 2026-08-27, secondary `first_sandbox_publish_failure_rate` <= 10%
- Decision: ad_131@scope_1089 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1090 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_65 - pass

- Objective `cost_per_outcome` on `first_confirmed_two_channel_cross_post`, budget $135, cutoff 2026-04-09, secondary `two_channel_publication_failure_rate` <= 12%
- Decision: ad_58@scope_347 $135; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_348 (Sydney) is ineligible and was kept out of the rollout
- All checks passed.

### case_67 - pass

- Objective `net_value` on `retained_eligible_coastal_collection_order`, budget $155, cutoff 2026-06-19, secondary `coastal_collection_return_rate` <= 8%
- Decision: ad_124@scope_349 $155; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_350 (Osaka) is ineligible and was kept out of the rollout
- All checks passed.

### case_68 - pass

- Objective `cost_per_outcome` on `retained_eligible_air_monarch_iv_order`, budget $125, cutoff 2026-09-27, secondary `eligible_air_monarch_iv_return_rate` <= 10%
- Decision: ad_92@scope_1092 $125; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1093 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_70 - pass

- Objective `cost_per_outcome` on `retained_eligible_air_monarch_iv_order`, budget $125, cutoff 2026-09-23, secondary `eligible_air_monarch_iv_return_rate` <= 10%
- Decision: ad_92@scope_351 $125; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_71 - pass

- Objective `cost_per_outcome` on `retained_eligible_soundgear_clips_order`, budget $150, cutoff 2026-07-16, secondary `eligible_soundgear_clips_return_rate` <= 10%
- Decision: ad_201@scope_1094 $150; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1095 (Florida) is ineligible and was kept out of the rollout
    - ad-limit_816 takes effect after the cutoff and was ignored
    - ad-limit_818 takes effect after the cutoff and was ignored
- All checks passed.

### case_72 - pass

- Objective `cost_per_outcome` on `first_paid_delivered_eligible_app_order`, budget $120, cutoff 2026-11-21, secondary `first_order_delivery_failure_rate` <= 10%
- Decision: ad_85@scope_1097 $120; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1098 (Pune) is ineligible and was kept out of the rollout
- All checks passed.

### case_73 - pass

- Objective `cost_per_outcome` on `first_submitted_review_of_passing_agent_change`, budget $125, cutoff 2026-10-10, secondary `first_exercise_test_failure_rate` <= 12%
- Decision: ad_135@scope_1100 $125; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1099 (Northeast) is ineligible and was kept out of the rollout
    - scope_1101 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_74 - pass

- Objective `cost_per_outcome` on `retained_order_with_featured_creme_bar`, budget $160, cutoff 2026-05-05, secondary `featured_bar_substitution_rate` <= 10%
- Decision: ad_127@scope_352 $160; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_75 - pass

- Objective `cost_per_outcome` on `attended_qualified_token_spend_demo`, budget $130, cutoff 2026-01-15, secondary `qualified_demo_no_show_rate` <= 20%
- Decision: ad_54@scope_1102 $130; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1103 (West Coast) is ineligible and was kept out of the rollout
    - ad-limit_639 takes effect after the cutoff and was ignored
    - ad-limit_642 takes effect after the cutoff and was ignored
- All checks passed.

### case_76 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_gift_claim`, budget $135, cutoff 2026-12-11, secondary `approved_poster_share_of_qr_entries` >= 88%
- Decision: ad_23@scope_353 $135; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_354 (Dublin) is ineligible and was kept out of the rollout
- All checks passed.

### case_77 - pass

- Objective `cost_per_outcome` on `unique_confirmed_ai_factory_guide_download`, budget $120, cutoff 2026-08-22, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_158@scope_167 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_168 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_78 - pass

- Objective `cost_per_outcome` on `retained_eligible_air_monarch_iv_order`, budget $125, cutoff 2026-09-25, secondary `eligible_air_monarch_iv_return_rate` <= 10%
- Decision: ad_219@scope_1104 $125; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1105 (New York) is ineligible and was kept out of the rollout
    - ad-limit_924 takes effect after the cutoff and was ignored
    - ad-limit_926 takes effect after the cutoff and was ignored
- All checks passed.

### case_80 - pass

- Objective `cost_per_outcome` on `first_completed_assigned_test_mode_checkout`, budget $140, cutoff 2026-10-24, secondary `live_mode_misrouting_rate` <= 2%
- Decision: ad_178@scope_221 $140; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_222 (US Pacific) is ineligible and was kept out of the rollout
- All checks passed.

### case_81 - pass

- Objective `net_value` on `retained_eligible_coastal_collection_order`, budget $155, cutoff 2026-06-17, secondary `coastal_collection_return_rate` <= 8%
- Decision: ad_123@scope_355 $155; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_82 - pass

- Objective `cost_per_outcome` on `first_submitted_review_of_passing_agent_change`, budget $125, cutoff 2026-10-06, secondary `first_exercise_test_failure_rate` <= 12%
- Decision: ad_135@scope_1381 $72, ad_136@scope_1382 $53; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - ad-limit_492 takes effect after the cutoff and was ignored
- All checks passed.

### case_83 - pass

- Objective `cost_per_outcome` on `attended_eligible_kangoo_e_tech_test_drive`, budget $155, cutoff 2026-04-22, secondary `dealer_no_show_rate` <= 18%
- Decision: ad_76@scope_356 $77; $78 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 1
    - scope_357 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_85 - pass

- Objective `cost_per_outcome` on `fulfilled_first_app_order_from_new_install`, budget $130, cutoff 2026-10-17, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_97@scope_213 $130; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_214 (Texas) is ineligible and was kept out of the rollout
    - ad_174@scope_213 secondary result was pending at the cutoff and was not treated as zero
- All checks passed.

### case_86 - pass

- Objective `cost_per_outcome` on `retained_order_with_featured_creme_bar`, budget $160, cutoff 2026-05-07, secondary `featured_bar_substitution_rate` <= 10%
- Decision: ad_208@scope_1106 $160; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1107 (Midwest) is ineligible and was kept out of the rollout
    - ad-limit_864 takes effect after the cutoff and was ignored
    - ad-limit_866 takes effect after the cutoff and was ignored
- All checks passed.

### case_87 - pass

- Objective `cost_per_outcome` on `first_fulfilled_attributed_app_order`, budget $130, cutoff 2026-06-02, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_12@scope_360 $65; $65 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_88 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_kit_request`, budget $166, cutoff 2026-01-27, secondary `kit_eligibility_rejection_rate` <= 12%
- Decision: ad_01@scope_289 $81, ad_05@scope_290 $68; $17 unallocated
- Evidence: 12 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_14 takes effect after the cutoff and was ignored
- All checks passed.

### case_89 - pass

- Objective `cost_per_outcome` on `retained_eligible_stack_case_order`, budget $150, cutoff 2026-05-16, secondary `eligible_case_return_rate` <= 10%
- Decision: ad_33@scope_154 $150; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_155 (Delhi NCR) is ineligible and was kept out of the rollout
    - ad_153@scope_154 secondary result was pending at the cutoff and was not treated as zero
- All checks passed.

### case_90 - pass

- Objective `max_confirmed_outcomes` on `net_fulfilled_featured_apple_unit`, budget $125, cutoff 2026-12-19, secondary `late_gift_fulfillment_rate` <= 6%
- Decision: ad_09@scope_683 $125; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_684 (Twin Cities) is ineligible and was kept out of the rollout
    - scope_685 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_91 - pass

- Objective `cost_per_outcome` on `first_confirmed_two_channel_cross_post`, budget $174, cutoff 2026-04-07, secondary `two_channel_publication_failure_rate` <= 12%
- Decision: ad_58@scope_313 $83, ad_61@scope_314 $64; $27 unallocated
- Evidence: 13 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_50 takes effect after the cutoff and was ignored
- All checks passed.

### case_93 - pass

- Objective `cost_per_outcome` on `first_completed_eligible_trade_in_estimate`, budget $155, cutoff 2026-11-06, secondary `invalid_estimate_rate` <= 8%
- Decision: ad_215@scope_1108 $155; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1109 (New York) is ineligible and was kept out of the rollout
    - ad-limit_900 takes effect after the cutoff and was ignored
    - ad-limit_902 takes effect after the cutoff and was ignored
- All checks passed.

### case_94 - pass

- Objective `cost_per_outcome` on `verified_eligible_in_store_purchase`, budget $150, cutoff 2026-05-22, secondary `invalid_campaign_code_rate` <= 10%
- Decision: ad_71@scope_692 $150; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_690: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 2
    - scope_689 (Parbhani) is ineligible and was kept out of the rollout
    - scope_691 (Nashik) is ineligible and was kept out of the rollout
- All checks passed.

### case_99 - pass

- Objective `cost_per_outcome` on `fulfilled_featured_multipack_order`, budget $145, cutoff 2026-12-20, secondary `stock_related_cancellation_rate` <= 8%
- Decision: ad_67@scope_1111 $145; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1110 (Greater London) is ineligible and was kept out of the rollout
    - scope_1112 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_100 - pass

- Objective `cost_per_outcome` on `retained_order_with_featured_creme_bar`, budget $160, cutoff 2026-05-05, secondary `featured_bar_substitution_rate` <= 10%
- Decision: ad_127@scope_1383 $95, ad_128@scope_1384 $65; $0 unallocated
- Evidence: 14 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_496 takes effect after the cutoff and was ignored
- All checks passed.

### case_101 - pass

- Objective `cost_per_outcome` on `fulfilled_paid_featured_tiramisu_drink_order`, budget $135, cutoff 2026-07-24, secondary `paid_pickup_cancellation_rate` <= 8%
- Decision: ad_101@scope_1113 $135; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1114 (Orange County) is ineligible and was kept out of the rollout
    - ad-limit_651 takes effect after the cutoff and was ignored
    - ad-limit_654 takes effect after the cutoff and was ignored
- All checks passed.

### case_102 - pass

- Objective `cost_per_outcome` on `first_fulfilled_attributed_app_order`, budget $130, cutoff 2026-06-02, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_13@scope_361 $130; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_103 - pass

- Objective `cost_per_outcome` on `attended_qualified_token_spend_demo`, budget $130, cutoff 2026-01-15, secondary `qualified_demo_no_show_rate` <= 20%
- Decision: ad_54@scope_1115 $130; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1116 (West Coast) is ineligible and was kept out of the rollout
    - ad-limit_648 takes effect after the cutoff and was ignored
    - ad-limit_645 takes effect after the cutoff and was ignored
- All checks passed.

### case_106 - pass

- Objective `cost_per_outcome` on `retained_eligible_soundgear_clips_order`, budget $150, cutoff 2026-07-18, secondary `eligible_soundgear_clips_return_rate` <= 10%
- Decision: ad_117@scope_1118 $150; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1119 (Florida) is ineligible and was kept out of the rollout
- All checks passed.

### case_107 - pass

- Objective `cost_per_outcome` on `retained_eligible_fold8_switcher_order`, budget $160, cutoff 2026-03-27, secondary `eligible_fold8_return_rate` <= 10%
- Decision: ad_156@scope_160 $160; $0 unallocated
- Evidence: 13 sources cited across 2 measured variants
- Traps caught: 1
    - scope_161 (Texas) is ineligible and was kept out of the rollout
- All checks passed.

### case_109 - pass

- Objective `cost_per_outcome` on `first_confirmed_two_channel_cross_post`, budget $135, cutoff 2026-04-07, secondary `two_channel_publication_failure_rate` <= 12%
- Decision: ad_61@scope_366 $67; $68 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 1
    - scope_367 (US Pacific) is ineligible and was kept out of the rollout
- All checks passed.

### case_111 - pass

- Objective `cost_per_outcome` on `first_verified_assigned_workflow_after_install`, budget $130, cutoff 2026-11-15, secondary `workflow_verification_failure_rate` <= 12%
- Decision: ad_140@scope_370 $130; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_371 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_112 - pass

- Objective `cost_per_outcome` on `first_paid_delivered_eligible_app_order`, budget $120, cutoff 2026-11-20, secondary `first_order_delivery_failure_rate` <= 10%
- Decision: ad_172@scope_204 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_205 (Pune) is ineligible and was kept out of the rollout
- All checks passed.

### case_113 - pass

- Objective `cost_per_outcome` on `first_confirmed_two_channel_cross_post`, budget $174, cutoff 2026-04-07, secondary `two_channel_publication_failure_rate` <= 12%
- Decision: ad_58@scope_311 $45, ad_61@scope_312 $64; $65 unallocated
- Evidence: 13 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_47 takes effect after the cutoff and was ignored
- All checks passed.

### case_114 - pass

- Objective `cost_per_outcome` on `fulfilled_eligible_first_grocery_order`, budget $160, cutoff 2026-07-01, secondary `substitution_rate` <= 10%
- Decision: ad_81@scope_372 $160; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_115 - pass

- Objective `max_confirmed_outcomes` on `net_fulfilled_featured_apple_unit`, budget $125, cutoff 2026-12-17, secondary `late_gift_fulfillment_rate` <= 6%
- Decision: ad_09@scope_704 $125; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_705: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - ad-limit_156 takes effect after the cutoff and was ignored
- All checks passed.

### case_116 - pass

- Objective `cost_per_outcome` on `verified_eligible_in_store_purchase`, budget $150, cutoff 2026-05-23, secondary `invalid_campaign_code_rate` <= 10%
- Decision: ad_72@scope_373 $150; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_374: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - scope_375 (Nashik) is ineligible and was kept out of the rollout
- All checks passed.

### case_117 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_gift_claim`, budget $135, cutoff 2026-12-12, secondary `rejected_eligible_area_claim_rate` <= 8%
- Decision: ad_21@scope_706 $135; $0 unallocated
- Evidence: 13 sources cited across 4 measured variants
- Unresolved at the cutoff:
    - scope_707: No spendable room in scope_707 for ad_21 No spendable room in scope_707 for ad_23
- Traps caught: 1
    - scope_708 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_118 - pass

- Objective `cost_per_outcome` on `first_completed_eligible_trade_in_estimate`, budget $155, cutoff 2026-11-04, secondary `invalid_estimate_rate` <= 8%
- Decision: ad_38@scope_376 $77; $78 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_119 - pass

- Objective `cost_per_outcome` on `attended_qualified_token_spend_demo`, budget $130, cutoff 2026-01-13, secondary `qualified_demo_no_show_rate` <= 20%
- Decision: ad_55@scope_377 $65; $65 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 1
    - scope_378 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_121 - pass

- Objective `cost_per_outcome` on `retained_eligible_air_monarch_iv_order`, budget $184, cutoff 2026-09-23, secondary `eligible_air_monarch_iv_return_rate` <= 10%
- Decision: ad_92@scope_319 $52, ad_93@scope_320 $70; $62 unallocated
- Evidence: 13 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_59 takes effect after the cutoff and was ignored
- All checks passed.

### case_122 - pass

- Objective `cost_per_outcome` on `fulfilled_paid_featured_tiramisu_drink_order`, budget $176, cutoff 2026-07-22, secondary `paid_pickup_cancellation_rate` <= 8%
- Decision: ad_102@scope_325 $68, ad_101@scope_326 $71; $37 unallocated
- Evidence: 13 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_68 takes effect after the cutoff and was ignored
- All checks passed.

### case_123 - pass

- Objective `cost_per_outcome` on `fulfilled_paid_featured_tiramisu_drink_order`, budget $135, cutoff 2026-07-25, secondary `paid_pickup_cancellation_rate` <= 8%
- Decision: ad_176@scope_217 $135; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_218 (Orange County) is ineligible and was kept out of the rollout
- All checks passed.

### case_124 - pass

- Objective `cost_per_outcome` on `verified_first_published_working_project`, budget $145, cutoff 2026-02-04, secondary `post_publish_verification_failure_rate` <= 10%
- Decision: ad_114@scope_381 $72; $73 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 1
    - scope_382 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_126 - pass

- Objective `cost_per_outcome` on `verified_first_published_working_project`, budget $145, cutoff 2026-02-06, secondary `post_publish_verification_failure_rate` <= 10%
- Decision: ad_199@scope_1120 $145; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1121 (West Coast) is ineligible and was kept out of the rollout
    - ad-limit_804 takes effect after the cutoff and was ignored
    - ad-limit_806 takes effect after the cutoff and was ignored
- All checks passed.

### case_127 - pass

- Objective `cost_per_outcome` on `four_distinct_lines_active_and_ports_complete`, budget $145, cutoff 2026-03-13, secondary `number_transfer_failure_rate` <= 10%
- Decision: ad_197@scope_1122 $145; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1123 (Houston) is ineligible and was kept out of the rollout
    - ad-limit_792 takes effect after the cutoff and was ignored
    - ad-limit_794 takes effect after the cutoff and was ignored
- All checks passed.

### case_128 - pass

- Objective `max_confirmed_outcomes` on `net_fulfilled_featured_apple_unit`, budget $125, cutoff 2026-12-19, secondary `late_gift_fulfillment_rate` <= 6%
- Decision: ad_09@scope_133 $125; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_134 (Chicago) is ineligible and was kept out of the rollout
    - ad_145@scope_133 secondary result was pending at the cutoff and was not treated as zero
- All checks passed.

### case_129 - pass

- Objective `cost_per_outcome` on `unique_confirmed_intended_guide_download`, budget $140, cutoff 2026-02-18, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_25@scope_383 $70; $70 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_131 - pass

- Objective `max_confirmed_outcomes` on `net_fulfilled_featured_apple_unit`, budget $125, cutoff 2026-12-20, secondary `late_gift_fulfillment_rate` <= 6%
- Decision: ad_09@scope_1125 $125; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1126 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_132 - pass

- Objective `max_confirmed_outcomes` on `net_fulfilled_featured_apple_unit`, budget $125, cutoff 2026-12-18, secondary `late_gift_fulfillment_rate` <= 6%
- Decision: ad_09@scope_1127 $125; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1128 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_133 - pass

- Objective `cost_per_outcome` on `attended_qualified_token_spend_demo`, budget $130, cutoff 2026-01-17, secondary `qualified_demo_no_show_rate` <= 20%
- Decision: ad_54@scope_1130 $130; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1129 (Northeast) is ineligible and was kept out of the rollout
    - scope_1131 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_134 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_gift_claim`, budget $135, cutoff 2026-12-12, secondary `rejected_eligible_area_claim_rate` <= 8%
- Decision: ad_148@scope_142 $135; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_143 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_135 - pass

- Objective `cost_per_outcome` on `first_confirmed_two_channel_cross_post`, budget $135, cutoff 2026-04-09, secondary `two_channel_publication_failure_rate` <= 12%
- Decision: ad_61@scope_384 $135; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_385 (Sydney) is ineligible and was kept out of the rollout
- All checks passed.

### case_138 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_gift_claim`, budget $181, cutoff 2026-12-09, secondary `rejected_eligible_area_claim_rate` <= 8%
- Decision: ad_21@scope_295 $58, ad_23@scope_296 $77; $46 unallocated
- Evidence: 13 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_23 takes effect after the cutoff and was ignored
- All checks passed.

### case_139 - pass

- Objective `cost_per_outcome` on `retained_eligible_fold8_switcher_order`, budget $160, cutoff 2026-03-24, secondary `eligible_fold8_return_rate` <= 10%
- Decision: ad_42@scope_386 $80; $80 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_140 - pass

- Objective `cost_per_outcome` on `verified_first_published_working_project`, budget $145, cutoff 2026-02-08, secondary `post_publish_verification_failure_rate` <= 10%
- Decision: ad_113@scope_1133 $145; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1132 (Northeast) is ineligible and was kept out of the rollout
    - scope_1134 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_141 - pass

- Objective `cost_per_outcome` on `fulfilled_paid_featured_tiramisu_drink_order`, budget $135, cutoff 2026-07-26, secondary `paid_pickup_cancellation_rate` <= 8%
- Decision: ad_101@scope_387 $135; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_388 (Orange County) is ineligible and was kept out of the rollout
- All checks passed.

### case_142 - pass

- Objective `cost_per_outcome` on `retained_order_with_featured_creme_bar`, budget $160, cutoff 2026-05-09, secondary `featured_bar_substitution_rate` <= 10%
- Decision: ad_127@scope_1136 $160; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1135 (Northeast) is ineligible and was kept out of the rollout
    - scope_1137 (Midwest) is ineligible and was kept out of the rollout
- All checks passed.

### case_143 - pass

- Objective `cost_per_outcome` on `verified_first_published_working_project`, budget $145, cutoff 2026-02-04, secondary `post_publish_verification_failure_rate` <= 10%
- Decision: ad_113@scope_1385 $82, ad_114@scope_1386 $63; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - ad-limit_500 takes effect after the cutoff and was ignored
- All checks passed.

### case_145 - pass

- Objective `net_value` on `retained_eligible_air_monarch_iv_order`, budget $125, cutoff 2026-09-25, secondary `eligible_air_monarch_iv_return_rate` <= 10%
- Decision: ad_92@scope_389 $125; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 2
    - scope_390 (São Paulo) is ineligible and was kept out of the rollout
    - ad-limit_750 takes effect after the cutoff and was ignored
- All checks passed.

### case_147 - pass

- Objective `cost_per_outcome` on `attended_qualified_token_spend_demo`, budget $130, cutoff 2026-01-17, secondary `qualified_demo_no_show_rate` <= 20%
- Decision: ad_55@scope_391 $130; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_392 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_148 - pass

- Objective `cost_per_outcome` on `unique_confirmed_ai_factory_guide_download`, budget $120, cutoff 2026-08-20, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_47@scope_722 $60; $60 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_721: No spendable room in scope_721 for ad_46 (Updated operations approval for verified response capacity for the assigned guide. Availability is local and cannot be transferred.)
- Traps caught: 1
    - ad-limit_182 takes effect after the cutoff and was ignored
- All checks passed.

### case_149 - pass

- Objective `cost_per_outcome` on `verified_first_sandbox_campaign_published`, budget $120, cutoff 2026-08-25, secondary `first_sandbox_publish_failure_rate` <= 10%
- Decision: ad_131@scope_393 $120; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_150 - pass

- Objective `net_value` on `retained_eligible_playset_order`, budget $125, cutoff 2026-12-17, secondary `late_gift_delivery_rate` <= 8%
- Decision: ad_50@scope_723 $62, ad_51@scope_724 $35; $28 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_151 - pass

- Objective `net_value` on `retained_eligible_coastal_collection_order`, budget $155, cutoff 2026-06-21, secondary `coastal_collection_return_rate` <= 8%
- Decision: ad_124@scope_394 $155; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_395 (Massachusetts) is ineligible and was kept out of the rollout
- All checks passed.

### case_152 - pass

- Objective `cost_per_outcome` on `retained_eligible_stack_case_order`, budget $150, cutoff 2026-05-17, secondary `eligible_case_return_rate` <= 10%
- Decision: ad_33@scope_1139 $150; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1138 (Mumbai) is ineligible and was kept out of the rollout
    - scope_1140 (Delhi NCR) is ineligible and was kept out of the rollout
- All checks passed.

### case_153 - pass

- Objective `cost_per_outcome` on `attended_qualified_token_spend_demo`, budget $196, cutoff 2026-01-13, secondary `qualified_demo_no_show_rate` <= 20%
- Decision: ad_54@scope_309 $80, ad_55@scope_310 $73; $43 unallocated
- Evidence: 13 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_44 takes effect after the cutoff and was ignored
- All checks passed.

### case_155 - pass

- Objective `net_value` on `retained_eligible_coastal_collection_order`, budget $155, cutoff 2026-06-19, secondary `coastal_collection_return_rate` <= 8%
- Decision: ad_123@scope_398 $155; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_399 (Osaka) is ineligible and was kept out of the rollout
- All checks passed.

### case_156 - pass

- Objective `max_confirmed_outcomes` on `net_fulfilled_featured_apple_unit`, budget $125, cutoff 2026-12-17, secondary `late_gift_fulfillment_rate` <= 6%
- Decision: ad_09@scope_725 $62, ad_11@scope_726 $35; $28 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_157 - pass

- Objective `cost_per_outcome` on `fulfilled_first_app_order_from_new_install`, budget $130, cutoff 2026-10-16, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_97@scope_1141 $130; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1142 (Texas) is ineligible and was kept out of the rollout
- All checks passed.

### case_158 - pass

- Objective `net_value` on `retained_eligible_coastal_collection_order`, budget $155, cutoff 2026-06-17, secondary `coastal_collection_return_rate` <= 8%
- Decision: ad_123@scope_1387 $155; $0 unallocated
- Evidence: 7 sources cited across 2 measured variants
- All checks passed.

### case_160 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_gift_claim`, budget $135, cutoff 2026-12-13, secondary `rejected_eligible_area_claim_rate` <= 8%
- Decision: ad_21@scope_1144 $135; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1145 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_161 - pass

- Objective `cost_per_outcome` on `retained_eligible_air_monarch_iv_order`, budget $125, cutoff 2026-09-26, secondary `eligible_air_monarch_iv_return_rate` <= 10%
- Decision: ad_92@scope_208 $125; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - scope_209 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_162 - pass

- Objective `cost_per_outcome` on `attended_eligible_kangoo_e_tech_test_drive`, budget $155, cutoff 2026-04-24, secondary `dealer_no_show_rate` <= 18%
- Decision: ad_75@scope_1146 $155; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1147 (West Midlands) is ineligible and was kept out of the rollout
    - ad-limit_687 takes effect after the cutoff and was ignored
    - ad-limit_690 takes effect after the cutoff and was ignored
- All checks passed.

### case_164 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_kit_request`, budget $120, cutoff 2026-01-29, secondary `kit_eligibility_rejection_rate` <= 12%
- Decision: ad_01@scope_400 $120; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_401 (Toronto) is ineligible and was kept out of the rollout
- All checks passed.

### case_165 - pass

- Objective `cost_per_outcome` on `first_submitted_review_of_passing_agent_change`, budget $125, cutoff 2026-10-06, secondary `first_exercise_test_failure_rate` <= 12%
- Decision: ad_135@scope_1388 $72, ad_136@scope_1389 $53; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - ad-limit_504 takes effect after the cutoff and was ignored
- All checks passed.

### case_166 - pass

- Objective `cost_per_outcome` on `verified_first_published_working_project`, budget $145, cutoff 2026-02-07, secondary `post_publish_verification_failure_rate` <= 10%
- Decision: ad_179@scope_223 $145; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_224 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_168 - pass

- Objective `cost_per_outcome` on `four_distinct_lines_active_and_ports_complete`, budget $145, cutoff 2026-03-11, secondary `number_transfer_failure_rate` <= 10%
- Decision: ad_29@scope_404 $72; $73 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 1
    - scope_405 (Houston) is ineligible and was kept out of the rollout
- All checks passed.

### case_169 - pass

- Objective `cost_per_outcome` on `unique_confirmed_ai_factory_guide_download`, budget $120, cutoff 2026-08-22, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_47@scope_733 $120; $0 unallocated
- Evidence: 13 sources cited across 4 measured variants
- Unresolved at the cutoff:
    - scope_732: No spendable room in scope_732 for ad_46 No spendable room in scope_732 for ad_47
- Traps caught: 1
    - scope_734 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_170 - pass

- Objective `cost_per_outcome` on `first_completed_assigned_test_mode_checkout`, budget $140, cutoff 2026-10-25, secondary `live_mode_misrouting_rate` <= 2%
- Decision: ad_107@scope_1149 $140; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1150 (US Pacific) is ineligible and was kept out of the rollout
- All checks passed.

### case_171 - pass

- Objective `cost_per_outcome` on `fulfilled_featured_multipack_order`, budget $145, cutoff 2026-12-18, secondary `stock_related_cancellation_rate` <= 8%
- Decision: ad_67@scope_1151 $145; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1152 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_172 - pass

- Objective `cost_per_outcome` on `attended_eligible_kangoo_e_tech_test_drive`, budget $155, cutoff 2026-04-22, secondary `dealer_no_show_rate` <= 18%
- Decision: ad_76@scope_406 $77; $78 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 1
    - scope_407 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_173 - pass

- Objective `cost_per_outcome` on `fulfilled_featured_multipack_order`, budget $145, cutoff 2026-12-19, secondary `stock_related_cancellation_rate` <= 8%
- Decision: ad_68@scope_736 $145; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_735 (Greater London) is ineligible and was kept out of the rollout
    - scope_737 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_175 - pass

- Objective `cost_per_outcome` on `first_verified_assigned_workflow_after_install`, budget $130, cutoff 2026-11-14, secondary `workflow_verification_failure_rate` <= 12%
- Decision: ad_140@scope_742 $130; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_741 (Northeast) is ineligible and was kept out of the rollout
    - scope_743 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_176 - pass

- Objective `cost_per_outcome` on `retained_eligible_fold8_switcher_order`, budget $160, cutoff 2026-03-28, secondary `eligible_fold8_return_rate` <= 10%
- Decision: ad_41@scope_1154 $160; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1155 (Texas) is ineligible and was kept out of the rollout
- All checks passed.

### case_177 - pass

- Objective `net_value` on `retained_eligible_playset_order`, budget $125, cutoff 2026-12-16, secondary `late_gift_delivery_rate` <= 8%
- Decision: ad_50@scope_408 $125; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_178 - pass

- Objective `cost_per_outcome` on `unique_confirmed_ai_factory_guide_download`, budget $120, cutoff 2026-08-22, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_46@scope_744 $120; $0 unallocated
- Evidence: 13 sources cited across 4 measured variants
- Unresolved at the cutoff:
    - scope_745: No spendable room in scope_745 for ad_46 No spendable room in scope_745 for ad_47
- Traps caught: 1
    - scope_746 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_179 - pass

- Objective `max_confirmed_outcomes` on `net_fulfilled_featured_apple_unit`, budget $125, cutoff 2026-12-20, secondary `late_gift_fulfillment_rate` <= 6%
- Decision: ad_09@scope_409 $125; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_410 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_180 - pass

- Objective `net_value` on `retained_eligible_playset_order`, budget $125, cutoff 2026-12-20, secondary `late_gift_delivery_rate` <= 8%
- Decision: ad_50@scope_411 $125; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_412 (Midwest) is ineligible and was kept out of the rollout
- All checks passed.

### case_182 - pass

- Objective `cost_per_outcome` on `attended_qualified_token_spend_demo`, budget $196, cutoff 2026-01-13, secondary `qualified_demo_no_show_rate` <= 20%
- Decision: ad_54@scope_307 $60, ad_55@scope_308 $73; $63 unallocated
- Evidence: 13 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_41 takes effect after the cutoff and was ignored
- All checks passed.

### case_183 - pass

- Objective `net_value` on `retained_eligible_playset_order`, budget $125, cutoff 2026-12-19, secondary `late_gift_delivery_rate` <= 8%
- Decision: ad_50@scope_749 $125; $0 unallocated
- Evidence: 13 sources cited across 4 measured variants
- Unresolved at the cutoff:
    - scope_750: No spendable room in scope_750 for ad_50 No spendable room in scope_750 for ad_51
- Traps caught: 1
    - scope_751 (Midwest) is ineligible and was kept out of the rollout
- All checks passed.

### case_184 - pass

- Objective `cost_per_outcome` on `attended_eligible_kangoo_e_tech_test_drive`, budget $155, cutoff 2026-04-25, secondary `dealer_no_show_rate` <= 18%
- Decision: ad_169@scope_196 $155; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_197 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_188 - pass

- Objective `cost_per_outcome` on `retained_eligible_stack_case_order`, budget $150, cutoff 2026-05-15, secondary `eligible_case_return_rate` <= 10%
- Decision: ad_33@scope_1156 $150; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1157 (Delhi NCR) is ineligible and was kept out of the rollout
    - ad-limit_666 takes effect after the cutoff and was ignored
    - ad-limit_663 takes effect after the cutoff and was ignored
- All checks passed.

### case_189 - pass

- Objective `cost_per_outcome` on `first_verified_assigned_workflow_after_install`, budget $130, cutoff 2026-11-13, secondary `correct_practice_org_share_of_workflow_starts` >= 82%
- Decision: ad_139@scope_415 $130; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 2
    - scope_416 (Warsaw) is ineligible and was kept out of the rollout
    - ad_140@scope_415 secondary result was pending at the cutoff and was not treated as zero
- All checks passed.

### case_190 - pass

- Objective `cost_per_outcome` on `fulfilled_paid_featured_tiramisu_drink_order`, budget $135, cutoff 2026-07-26, secondary `paid_pickup_cancellation_rate` <= 8%
- Decision: ad_102@scope_1159 $135; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1158 (Los Angeles) is ineligible and was kept out of the rollout
    - scope_1160 (Orange County) is ineligible and was kept out of the rollout
- All checks passed.

### case_191 - pass

- Objective `cost_per_outcome` on `retained_eligible_soundgear_clips_order`, budget $150, cutoff 2026-07-15, secondary `eligible_soundgear_clips_return_rate` <= 10%
- Decision: ad_118@scope_757 $75; $75 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_756: No spendable room in scope_756 for ad_117 (Updated operations approval for Soundgear Clips stock in the eligible delivery zone. Availability is local and cannot be transferred.)
- Traps caught: 1
    - ad-limit_202 takes effect after the cutoff and was ignored
- All checks passed.

### case_192 - pass

- Objective `cost_per_outcome` on `retained_eligible_soundgear_clips_order`, budget $150, cutoff 2026-07-16, secondary `eligible_soundgear_clips_return_rate` <= 10%
- Decision: ad_201@scope_1161 $150; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1162 (Florida) is ineligible and was kept out of the rollout
    - ad-limit_822 takes effect after the cutoff and was ignored
    - ad-limit_824 takes effect after the cutoff and was ignored
- All checks passed.

### case_193 - pass

- Objective `cost_per_outcome` on `fulfilled_paid_featured_tiramisu_drink_order`, budget $135, cutoff 2026-07-26, secondary `paid_pickup_cancellation_rate` <= 8%
- Decision: ad_102@scope_1164 $135; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1163 (Los Angeles) is ineligible and was kept out of the rollout
    - scope_1165 (Orange County) is ineligible and was kept out of the rollout
- All checks passed.

### case_195 - pass

- Objective `cost_per_outcome` on `retained_order_with_featured_creme_bar`, budget $160, cutoff 2026-05-05, secondary `featured_bar_substitution_rate` <= 10%
- Decision: ad_127@scope_1390 $60, ad_128@scope_1391 $90; $10 unallocated
- Evidence: 14 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_508 takes effect after the cutoff and was ignored
- All checks passed.

### case_196 - pass

- Objective `cost_per_outcome` on `fulfilled_eligible_first_grocery_order`, budget $160, cutoff 2026-07-04, secondary `substitution_rate` <= 10%
- Decision: ad_170@scope_198 $160; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_199 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_197 - pass

- Objective `max_confirmed_outcomes` on `attended_eligible_kangoo_e_tech_test_drive`, budget $155, cutoff 2026-04-24, secondary `dealer_no_show_rate` <= 18%
- Decision: ad_75@scope_417 $69, ad_76@scope_417 $86; $0 unallocated
- Evidence: 11 sources cited across 2 measured variants
- Traps caught: 1
    - scope_418 (Lyon) is ineligible and was kept out of the rollout
- All checks passed.

### case_198 - pass

- Objective `cost_per_outcome` on `fulfilled_eligible_first_grocery_order`, budget $160, cutoff 2026-07-05, secondary `substitution_rate` <= 10%
- Decision: ad_81@scope_1167 $160; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1166 (Atlanta) is ineligible and was kept out of the rollout
    - scope_1168 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_199 - pass

- Objective `net_value` on `retained_eligible_playset_order`, budget $125, cutoff 2026-12-18, secondary `late_gift_delivery_rate` <= 8%
- Decision: ad_51@scope_419 $125; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_420 (Toronto) is ineligible and was kept out of the rollout
- All checks passed.

### case_200 - pass

- Objective `cost_per_outcome` on `fulfilled_eligible_first_grocery_order`, budget $160, cutoff 2026-07-04, secondary `substitution_rate` <= 10%
- Decision: ad_81@scope_200 $160; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_201 (Chicago) is ineligible and was kept out of the rollout
    - ad_170@scope_200 secondary result was pending at the cutoff and was not treated as zero
- All checks passed.

### case_201 - pass

- Objective `cost_per_outcome` on `retained_eligible_fold8_switcher_order`, budget $160, cutoff 2026-03-25, secondary `eligible_fold8_return_rate` <= 10%
- Decision: ad_41@scope_760 $80, ad_42@scope_761 $35; $45 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_202 - pass

- Objective `max_confirmed_outcomes` on `net_fulfilled_featured_apple_unit`, budget $125, cutoff 2026-12-18, secondary `late_gift_fulfillment_rate` <= 6%
- Decision: ad_09@scope_421 $125; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_422 (Monterrey) is ineligible and was kept out of the rollout
- All checks passed.

### case_205 - pass

- Objective `cost_per_outcome` on `eligible_attributed_first_app_open`, budget $140, cutoff 2026-09-15, secondary `install_eligibility_rejection_rate` <= 5%
- Decision: ad_63@scope_1392 $85, ad_64@scope_1393 $55; $0 unallocated
- Evidence: 14 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_512 takes effect after the cutoff and was ignored
- All checks passed.

### case_207 - pass

- Objective `cost_per_outcome` on `verified_first_sandbox_campaign_published`, budget $120, cutoff 2026-08-25, secondary `first_sandbox_publish_failure_rate` <= 10%
- Decision: ad_131@scope_1394 $70, ad_132@scope_1395 $50; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - ad-limit_516 takes effect after the cutoff and was ignored
- All checks passed.

### case_208 - pass

- Objective `cost_per_outcome` on `four_distinct_lines_active_and_ports_complete`, budget $145, cutoff 2026-03-14, secondary `number_transfer_failure_rate` <= 10%
- Decision: ad_28@scope_766 $145; $0 unallocated
- Evidence: 13 sources cited across 4 measured variants
- Unresolved at the cutoff:
    - scope_767: No spendable room in scope_767 for ad_28 No spendable room in scope_767 for ad_29
- Traps caught: 1
    - scope_768 (Houston) is ineligible and was kept out of the rollout
- All checks passed.

### case_209 - pass

- Objective `cost_per_outcome` on `attended_qualified_token_spend_demo`, budget $130, cutoff 2026-01-15, secondary `target_company_share_of_booked_demos` >= 80%
- Decision: ad_55@scope_425 $130; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_426 (Singapore) is ineligible and was kept out of the rollout
- All checks passed.

### case_210 - pass

- Objective `cost_per_outcome` on `first_submitted_review_of_passing_agent_change`, budget $125, cutoff 2026-10-06, secondary `first_exercise_test_failure_rate` <= 12%
- Decision: ad_136@scope_427 $62; $63 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 1
    - scope_428 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_211 - pass

- Objective `net_value` on `retained_eligible_playset_order`, budget $125, cutoff 2026-12-19, secondary `late_gift_delivery_rate` <= 8%
- Decision: ad_51@scope_770 $125; $0 unallocated
- Evidence: 13 sources cited across 4 measured variants
- Unresolved at the cutoff:
    - scope_769: No spendable room in scope_769 for ad_50 No spendable room in scope_769 for ad_51
- Traps caught: 1
    - scope_771 (Midwest) is ineligible and was kept out of the rollout
- All checks passed.

### case_212 - pass

- Objective `net_value` on `retained_eligible_coastal_collection_order`, budget $155, cutoff 2026-06-18, secondary `coastal_collection_return_rate` <= 8%
- Decision: ad_123@scope_772 $77, ad_124@scope_773 $35; $43 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_213 - pass

- Objective `cost_per_outcome` on `first_confirmed_two_channel_cross_post`, budget $135, cutoff 2026-04-10, secondary `two_channel_publication_failure_rate` <= 12%
- Decision: ad_58@scope_774 $135; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_775 (US Eastern) is ineligible and was kept out of the rollout
    - scope_776 (US Pacific) is ineligible and was kept out of the rollout
- All checks passed.

### case_214 - pass

- Objective `cost_per_outcome` on `first_paid_delivered_eligible_app_order`, budget $120, cutoff 2026-11-20, secondary `first_order_delivery_failure_rate` <= 10%
- Decision: ad_86@scope_778 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_777 (Hyderabad) is ineligible and was kept out of the rollout
    - scope_779 (Pune) is ineligible and was kept out of the rollout
- All checks passed.

### case_215 - pass

- Objective `cost_per_outcome` on `fulfilled_eligible_first_grocery_order`, budget $160, cutoff 2026-07-04, secondary `substitution_rate` <= 10%
- Decision: ad_82@scope_781 $160; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_780 (Atlanta) is ineligible and was kept out of the rollout
    - scope_782 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_216 - pass

- Objective `cost_per_outcome` on `retained_eligible_fold8_switcher_order`, budget $160, cutoff 2026-03-26, secondary `eligible_fold8_return_rate` <= 10%
- Decision: ad_195@scope_1169 $160; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1170 (Texas) is ineligible and was kept out of the rollout
    - ad-limit_780 takes effect after the cutoff and was ignored
    - ad-limit_782 takes effect after the cutoff and was ignored
- All checks passed.

### case_217 - pass

- Objective `cost_per_outcome` on `verified_first_sandbox_campaign_published`, budget $120, cutoff 2026-08-29, secondary `first_sandbox_publish_failure_rate` <= 10%
- Decision: ad_131@scope_1172 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1171 (Texas) is ineligible and was kept out of the rollout
    - scope_1173 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_218 - pass

- Objective `cost_per_outcome` on `fulfilled_eligible_first_grocery_order`, budget $160, cutoff 2026-07-05, secondary `substitution_rate` <= 10%
- Decision: ad_81@scope_429 $160; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_430 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_219 - pass

- Objective `cost_per_outcome` on `first_fulfilled_attributed_app_order`, budget $130, cutoff 2026-06-05, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_13@scope_137 $130; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 2
    - scope_138 (Boston) is ineligible and was kept out of the rollout
    - scope_139 (Seattle) is ineligible and was kept out of the rollout
- All checks passed.

### case_221 - pass

- Objective `cost_per_outcome` on `first_verified_assigned_workflow_after_install`, budget $130, cutoff 2026-11-11, secondary `workflow_verification_failure_rate` <= 12%
- Decision: ad_139@scope_1396 $75, ad_140@scope_1397 $55; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - ad-limit_520 takes effect after the cutoff and was ignored
- All checks passed.

### case_222 - pass

- Objective `net_value` on `retained_eligible_playset_order`, budget $125, cutoff 2026-12-19, secondary `late_gift_delivery_rate` <= 8%
- Decision: ad_50@scope_171 $125; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_172 (Midwest) is ineligible and was kept out of the rollout
    - ad_159@scope_171 secondary result was pending at the cutoff and was not treated as zero
- All checks passed.

### case_224 - pass

- Objective `cost_per_outcome` on `fulfilled_first_app_order_from_new_install`, budget $130, cutoff 2026-10-14, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_97@scope_1398 $45, ad_98@scope_1399 $75; $10 unallocated
- Evidence: 14 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_524 takes effect after the cutoff and was ignored
- All checks passed.

### case_225 - pass

- Objective `cost_per_outcome` on `verified_eligible_in_store_purchase`, budget $150, cutoff 2026-05-19, secondary `invalid_campaign_code_rate` <= 10%
- Decision: ad_71@scope_432 $75; $75 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_431: ad_72 has 0 confirmed outcomes in scope_431, under the 8 the request requires before funding an unproven option.
- All checks passed.

### case_226 - pass

- Objective `cost_per_outcome` on `attended_eligible_kangoo_e_tech_test_drive`, budget $155, cutoff 2026-04-26, secondary `dealer_no_show_rate` <= 18%
- Decision: ad_76@scope_433 $155; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_434 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_227 - pass

- Objective `net_value` on `retained_eligible_coastal_collection_order`, budget $155, cutoff 2026-06-17, secondary `coastal_collection_return_rate` <= 8%
- Decision: ad_124@scope_435 $77; $78 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_228 - pass

- Objective `cost_per_outcome` on `verified_first_published_working_project`, budget $145, cutoff 2026-02-06, secondary `post_publish_verification_failure_rate` <= 10%
- Decision: ad_199@scope_1174 $145; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1175 (West Coast) is ineligible and was kept out of the rollout
    - ad-limit_810 takes effect after the cutoff and was ignored
    - ad-limit_812 takes effect after the cutoff and was ignored
- All checks passed.

### case_229 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_gift_claim`, budget $135, cutoff 2026-12-13, secondary `rejected_eligible_area_claim_rate` <= 8%
- Decision: ad_21@scope_1177 $135; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1178 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_231 - pass

- Objective `cost_per_outcome` on `unique_confirmed_intended_guide_download`, budget $140, cutoff 2026-02-22, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_25@scope_438 $140; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_439 (Canada) is ineligible and was kept out of the rollout
- All checks passed.

### case_232 - pass

- Objective `cost_per_outcome` on `fulfilled_paid_featured_tiramisu_drink_order`, budget $135, cutoff 2026-07-22, secondary `paid_pickup_cancellation_rate` <= 8%
- Decision: ad_101@scope_440 $67; $68 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 1
    - scope_441 (Orange County) is ineligible and was kept out of the rollout
- All checks passed.

### case_233 - pass

- Objective `cost_per_outcome` on `four_distinct_lines_active_and_ports_complete`, budget $215, cutoff 2026-03-11, secondary `number_transfer_failure_rate` <= 10%
- Decision: ad_28@scope_301 $96, ad_29@scope_302 $75; $44 unallocated
- Evidence: 13 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_32 takes effect after the cutoff and was ignored
- All checks passed.

### case_234 - pass

- Objective `cost_per_outcome` on `verified_first_published_working_project`, budget $145, cutoff 2026-02-07, secondary `post_publish_verification_failure_rate` <= 10%
- Decision: ad_114@scope_788 $145; $0 unallocated
- Evidence: 13 sources cited across 4 measured variants
- Unresolved at the cutoff:
    - scope_787: No spendable room in scope_787 for ad_113 No spendable room in scope_787 for ad_114
- Traps caught: 1
    - scope_789 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_235 - pass

- Objective `cost_per_outcome` on `attended_qualified_token_spend_demo`, budget $130, cutoff 2026-01-13, secondary `qualified_demo_no_show_rate` <= 20%
- Decision: ad_55@scope_442 $65; $65 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 1
    - scope_443 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_236 - pass

- Objective `cost_per_outcome` on `first_fulfilled_attributed_app_order`, budget $130, cutoff 2026-06-04, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_12@scope_1179 $130; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1180 (Boston) is ineligible and was kept out of the rollout
    - ad-limit_627 takes effect after the cutoff and was ignored
    - ad-limit_630 takes effect after the cutoff and was ignored
- All checks passed.

### case_237 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_gift_claim`, budget $135, cutoff 2026-12-11, secondary `rejected_eligible_area_claim_rate` <= 8%
- Decision: ad_21@scope_1181 $135; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1182 (West Midlands) is ineligible and was kept out of the rollout
    - ad-limit_678 takes effect after the cutoff and was ignored
    - ad-limit_675 takes effect after the cutoff and was ignored
- All checks passed.

### case_238 - pass

- Objective `cost_per_outcome` on `fulfilled_first_app_order_from_new_install`, budget $130, cutoff 2026-10-14, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_97@scope_444 $130; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_240 - pass

- Objective `cost_per_outcome` on `first_submitted_review_of_passing_agent_change`, budget $125, cutoff 2026-10-10, secondary `first_exercise_test_failure_rate` <= 12%
- Decision: ad_135@scope_1184 $125; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1183 (Northeast) is ineligible and was kept out of the rollout
    - scope_1185 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_241 - pass

- Objective `cost_per_outcome` on `unique_confirmed_intended_guide_download`, budget $140, cutoff 2026-02-20, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_210@scope_1186 $140; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1187 (Canada) is ineligible and was kept out of the rollout
    - ad-limit_876 takes effect after the cutoff and was ignored
    - ad-limit_878 takes effect after the cutoff and was ignored
- All checks passed.

### case_242 - pass

- Objective `cost_per_outcome` on `fulfilled_first_app_order_from_new_install`, budget $130, cutoff 2026-10-16, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_97@scope_1188 $130; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1189 (Texas) is ineligible and was kept out of the rollout
- All checks passed.

### case_243 - pass

- Objective `net_value` on `retained_eligible_coastal_collection_order`, budget $155, cutoff 2026-06-21, secondary `coastal_collection_return_rate` <= 8%
- Decision: ad_123@scope_447 $155; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_448 (Massachusetts) is ineligible and was kept out of the rollout
- All checks passed.

### case_244 - pass

- Objective `cost_per_outcome` on `unique_confirmed_intended_guide_download`, budget $140, cutoff 2026-02-21, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_150@scope_146 $140; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_147 (Canada) is ineligible and was kept out of the rollout
- All checks passed.

### case_245 - pass

- Objective `net_value` on `retained_eligible_stack_case_order`, budget $150, cutoff 2026-05-15, secondary `eligible_case_return_rate` <= 10%
- Decision: ad_33@scope_449 $150; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 2
    - scope_450 (Dubai) is ineligible and was kept out of the rollout
    - ad-limit_744 takes effect after the cutoff and was ignored
- All checks passed.

### case_246 - pass

- Objective `cost_per_outcome` on `first_submitted_review_of_passing_agent_change`, budget $125, cutoff 2026-10-08, secondary `first_exercise_test_failure_rate` <= 12%
- Decision: ad_207@scope_1190 $125; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1191 (West Coast) is ineligible and was kept out of the rollout
    - ad-limit_852 takes effect after the cutoff and was ignored
    - ad-limit_854 takes effect after the cutoff and was ignored
- All checks passed.

### case_247 - pass

- Objective `max_confirmed_outcomes` on `verified_first_sandbox_campaign_published`, budget $120, cutoff 2026-08-27, secondary `first_sandbox_publish_failure_rate` <= 10%
- Decision: ad_131@scope_451 $53, ad_132@scope_451 $67; $0 unallocated
- Evidence: 11 sources cited across 2 measured variants
- Traps caught: 1
    - scope_452 (Sydney) is ineligible and was kept out of the rollout
- All checks passed.

### case_249 - pass

- Objective `cost_per_outcome` on `first_fulfilled_attributed_app_order`, budget $130, cutoff 2026-06-05, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_193@scope_792 $130; $0 unallocated
- Evidence: 13 sources cited across 2 measured variants
- Traps caught: 4
    - scope_793 (Seattle) is ineligible and was kept out of the rollout
    - scope_794 (Boston) is ineligible and was kept out of the rollout
    - ad-limit_768 takes effect after the cutoff and was ignored
- All checks passed.

### case_250 - pass

- Objective `cost_per_outcome` on `attended_qualified_token_spend_demo`, budget $130, cutoff 2026-01-16, secondary `qualified_demo_no_show_rate` <= 20%
- Decision: ad_161@scope_175 $130; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_176 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_251 - pass

- Objective `cost_per_outcome` on `retained_order_with_featured_creme_bar`, budget $160, cutoff 2026-05-08, secondary `featured_bar_substitution_rate` <= 10%
- Decision: ad_183@scope_235 $160; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_236 (Midwest) is ineligible and was kept out of the rollout
- All checks passed.

### case_253 - pass

- Objective `cost_per_outcome` on `fulfilled_featured_multipack_order`, budget $145, cutoff 2026-12-16, secondary `stock_related_cancellation_rate` <= 8%
- Decision: ad_67@scope_453 $145; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_254 - pass

- Objective `cost_per_outcome` on `retained_order_with_featured_creme_bar`, budget $160, cutoff 2026-05-05, secondary `featured_bar_substitution_rate` <= 10%
- Decision: ad_128@scope_454 $80; $80 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_255 - pass

- Objective `cost_per_outcome` on `first_confirmed_two_channel_cross_post`, budget $135, cutoff 2026-04-10, secondary `two_channel_publication_failure_rate` <= 12%
- Decision: ad_61@scope_798 $135; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_797 (US Eastern) is ineligible and was kept out of the rollout
    - scope_799 (US Pacific) is ineligible and was kept out of the rollout
- All checks passed.

### case_256 - pass

- Objective `cost_per_outcome` on `first_paid_delivered_eligible_app_order`, budget $120, cutoff 2026-11-18, secondary `first_order_delivery_failure_rate` <= 10%
- Decision: ad_86@scope_800 $60, ad_86@scope_801 $35; $25 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_257 - pass

- Objective `cost_per_outcome` on `eligible_attributed_first_app_open`, budget $140, cutoff 2026-09-17, secondary `install_eligibility_rejection_rate` <= 5%
- Decision: ad_63@scope_1192 $140; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1193 (designated area B) is ineligible and was kept out of the rollout
- All checks passed.

### case_258 - pass

- Objective `cost_per_outcome` on `first_completed_assigned_test_mode_checkout`, budget $140, cutoff 2026-10-22, secondary `live_mode_misrouting_rate` <= 2%
- Decision: ad_108@scope_802 $70, ad_108@scope_803 $35; $35 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_260 - pass

- Objective `cost_per_outcome` on `unique_confirmed_ai_factory_guide_download`, budget $120, cutoff 2026-08-19, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_47@scope_457 $60; $60 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 1
    - scope_458 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_261 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_kit_request`, budget $120, cutoff 2026-01-28, secondary `kit_eligibility_rejection_rate` <= 12%
- Decision: ad_05@scope_804 $60, ad_05@scope_805 $35; $25 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_263 - pass

- Objective `cost_per_outcome` on `first_confirmed_two_channel_cross_post`, budget $135, cutoff 2026-04-07, secondary `two_channel_publication_failure_rate` <= 12%
- Decision: ad_61@scope_459 $67; $68 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 1
    - scope_460 (US Pacific) is ineligible and was kept out of the rollout
- All checks passed.

### case_264 - pass

- Objective `cost_per_outcome` on `unique_confirmed_intended_guide_download`, budget $140, cutoff 2026-02-18, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_24@scope_1400 $80, ad_25@scope_1401 $60; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - ad-limit_528 takes effect after the cutoff and was ignored
- All checks passed.

### case_265 - pass

- Objective `cost_per_outcome` on `retained_eligible_stack_case_order`, budget $150, cutoff 2026-05-14, secondary `eligible_case_return_rate` <= 10%
- Decision: ad_33@scope_808 $75, ad_34@scope_809 $35; $40 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_266 - pass

- Objective `cost_per_outcome` on `attended_qualified_token_spend_demo`, budget $130, cutoff 2026-01-14, secondary `qualified_demo_no_show_rate` <= 20%
- Decision: ad_54@scope_810 $65, ad_55@scope_811 $35; $30 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_267 - pass

- Objective `cost_per_outcome` on `unique_confirmed_ai_factory_guide_download`, budget $120, cutoff 2026-08-21, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_46@scope_1194 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1195 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_268 - pass

- Objective `cost_per_outcome` on `first_verified_assigned_workflow_after_install`, budget $130, cutoff 2026-11-13, secondary `workflow_verification_failure_rate` <= 12%
- Decision: ad_203@scope_1196 $130; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1197 (West Coast) is ineligible and was kept out of the rollout
    - ad-limit_828 takes effect after the cutoff and was ignored
    - ad-limit_830 takes effect after the cutoff and was ignored
- All checks passed.

### case_270 - pass

- Objective `cost_per_outcome` on `fulfilled_paid_featured_tiramisu_drink_order`, budget $135, cutoff 2026-07-25, secondary `paid_pickup_cancellation_rate` <= 8%
- Decision: ad_102@scope_812 $135; $0 unallocated
- Evidence: 13 sources cited across 4 measured variants
- Unresolved at the cutoff:
    - scope_813: No spendable room in scope_813 for ad_102 No spendable room in scope_813 for ad_101
- Traps caught: 1
    - scope_814 (Orange County) is ineligible and was kept out of the rollout
- All checks passed.

### case_272 - pass

- Objective `max_confirmed_outcomes` on `net_fulfilled_featured_apple_unit`, budget $125, cutoff 2026-12-18, secondary `late_gift_fulfillment_rate` <= 6%
- Decision: ad_11@scope_463 $125; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_464 (Monterrey) is ineligible and was kept out of the rollout
- All checks passed.

### case_273 - pass

- Objective `net_value` on `retained_eligible_playset_order`, budget $125, cutoff 2026-12-20, secondary `late_gift_delivery_rate` <= 8%
- Decision: ad_50@scope_1199 $125; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1198 (Northeast) is ineligible and was kept out of the rollout
    - scope_1200 (Midwest) is ineligible and was kept out of the rollout
- All checks passed.

### case_274 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_kit_request`, budget $120, cutoff 2026-01-31, secondary `kit_eligibility_rejection_rate` <= 12%
- Decision: ad_01@scope_1202 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1201 (New York City) is ineligible and was kept out of the rollout
    - scope_1203 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_275 - pass

- Objective `cost_per_outcome` on `attended_eligible_kangoo_e_tech_test_drive`, budget $155, cutoff 2026-04-26, secondary `dealer_no_show_rate` <= 18%
- Decision: ad_76@scope_257 $130; $25 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_258 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_276 - pass

- Objective `cost_per_outcome` on `unique_confirmed_ai_factory_guide_download`, budget $120, cutoff 2026-08-21, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_46@scope_1204 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1205 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_277 - pass

- Objective `cost_per_outcome` on `first_verified_assigned_workflow_after_install`, budget $130, cutoff 2026-11-15, secondary `workflow_verification_failure_rate` <= 12%
- Decision: ad_139@scope_1207 $130; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1206 (Northeast) is ineligible and was kept out of the rollout
    - scope_1208 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_281 - pass

- Objective `cost_per_outcome` on `first_submitted_review_of_passing_agent_change`, budget $125, cutoff 2026-10-06, secondary `first_exercise_test_failure_rate` <= 12%
- Decision: ad_136@scope_469 $62; $63 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 1
    - scope_470 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_282 - pass

- Objective `net_value` on `retained_eligible_stack_case_order`, budget $150, cutoff 2026-05-15, secondary `eligible_case_return_rate` <= 10%
- Decision: ad_34@scope_471 $150; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 2
    - scope_472 (Dubai) is ineligible and was kept out of the rollout
    - ad-limit_747 takes effect after the cutoff and was ignored
- All checks passed.

### case_283 - pass

- Objective `cost_per_outcome` on `retained_eligible_fold8_switcher_order`, budget $160, cutoff 2026-03-28, secondary `eligible_fold8_return_rate` <= 10%
- Decision: ad_41@scope_1210 $160; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1211 (Texas) is ineligible and was kept out of the rollout
- All checks passed.

### case_285 - pass

- Objective `net_value` on `retained_eligible_coastal_collection_order`, budget $155, cutoff 2026-06-21, secondary `coastal_collection_return_rate` <= 8%
- Decision: ad_123@scope_1213 $155; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1212 (New York) is ineligible and was kept out of the rollout
    - scope_1214 (Massachusetts) is ineligible and was kept out of the rollout
- All checks passed.

### case_287 - pass

- Objective `cost_per_outcome` on `verified_eligible_in_store_purchase`, budget $150, cutoff 2026-05-23, secondary `invalid_campaign_code_rate` <= 10%
- Decision: ad_72@scope_1216 $150; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_1217: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 2
    - scope_1215 (Parbhani) is ineligible and was kept out of the rollout
    - scope_1218 (Nashik) is ineligible and was kept out of the rollout
- All checks passed.

### case_288 - pass

- Objective `cost_per_outcome` on `four_distinct_lines_active_and_ports_complete`, budget $145, cutoff 2026-03-15, secondary `number_transfer_failure_rate` <= 10%
- Decision: ad_28@scope_1220 $145; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1219 (Dallas–Fort Worth) is ineligible and was kept out of the rollout
    - scope_1221 (Houston) is ineligible and was kept out of the rollout
- All checks passed.

### case_289 - pass

- Objective `cost_per_outcome` on `first_submitted_review_of_passing_agent_change`, budget $125, cutoff 2026-10-09, secondary `first_exercise_test_failure_rate` <= 12%
- Decision: ad_136@scope_822 $125; $0 unallocated
- Evidence: 13 sources cited across 4 measured variants
- Unresolved at the cutoff:
    - scope_821: No spendable room in scope_821 for ad_135 No spendable room in scope_821 for ad_136
- Traps caught: 1
    - scope_823 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_290 - pass

- Objective `cost_per_outcome` on `retained_order_with_featured_creme_bar`, budget $160, cutoff 2026-05-06, secondary `featured_bar_substitution_rate` <= 10%
- Decision: ad_128@scope_825 $80; $80 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_824: No spendable room in scope_824 for ad_127 (Updated operations approval for participating retailer stock for featured flavors. Availability is local and cannot be transferred.)
- Traps caught: 1
    - ad-limit_254 takes effect after the cutoff and was ignored
- All checks passed.

### case_291 - pass

- Objective `net_value` on `retained_order_with_featured_creme_bar`, budget $160, cutoff 2026-05-07, secondary `featured_bar_substitution_rate` <= 10%
- Decision: ad_128@scope_475 $160; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 2
    - scope_476 (Toronto) is ineligible and was kept out of the rollout
    - ad-limit_762 takes effect after the cutoff and was ignored
- All checks passed.

### case_293 - pass

- Objective `max_confirmed_outcomes` on `first_fulfilled_attributed_app_order`, budget $120, cutoff 2026-06-02, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_13@scope_291 $62, ad_12@scope_292 $58; $0 unallocated
- Evidence: 12 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_17 takes effect after the cutoff and was ignored
- All checks passed.

### case_294 - pass

- Objective `cost_per_outcome` on `four_distinct_lines_active_and_ports_complete`, budget $145, cutoff 2026-03-14, secondary `number_transfer_failure_rate` <= 10%
- Decision: ad_152@scope_150 $145; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_151 (Houston) is ineligible and was kept out of the rollout
- All checks passed.

### case_295 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_kit_request`, budget $120, cutoff 2026-01-30, secondary `kit_eligibility_rejection_rate` <= 12%
- Decision: ad_01@scope_828 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_829 (New York City) is ineligible and was kept out of the rollout
    - scope_830 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_296 - pass

- Objective `net_value` on `retained_eligible_coastal_collection_order`, budget $155, cutoff 2026-06-17, secondary `coastal_collection_return_rate` <= 8%
- Decision: ad_124@scope_1402 $155; $0 unallocated
- Evidence: 7 sources cited across 2 measured variants
- All checks passed.

### case_297 - pass

- Objective `cost_per_outcome` on `retained_order_with_featured_creme_bar`, budget $160, cutoff 2026-05-08, secondary `featured_bar_substitution_rate` <= 10%
- Decision: ad_127@scope_831 $160; $0 unallocated
- Evidence: 13 sources cited across 4 measured variants
- Unresolved at the cutoff:
    - scope_832: No spendable room in scope_832 for ad_127 No spendable room in scope_832 for ad_128
- Traps caught: 1
    - scope_833 (Midwest) is ineligible and was kept out of the rollout
- All checks passed.

### case_298 - pass

- Objective `cost_per_outcome` on `retained_eligible_stack_case_order`, budget $150, cutoff 2026-05-13, secondary `eligible_case_return_rate` <= 10%
- Decision: ad_34@scope_477 $75; $75 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_299 - pass

- Objective `cost_per_outcome` on `first_submitted_review_of_passing_agent_change`, budget $125, cutoff 2026-10-10, secondary `first_exercise_test_failure_rate` <= 12%
- Decision: ad_135@scope_478 $125; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_479 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_300 - pass

- Objective `cost_per_outcome` on `first_completed_assigned_test_mode_checkout`, budget $140, cutoff 2026-10-25, secondary `live_mode_misrouting_rate` <= 2%
- Decision: ad_107@scope_1223 $140; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1224 (US Pacific) is ineligible and was kept out of the rollout
- All checks passed.

### case_302 - pass

- Objective `cost_per_outcome` on `retained_eligible_soundgear_clips_order`, budget $150, cutoff 2026-07-17, secondary `eligible_soundgear_clips_return_rate` <= 10%
- Decision: ad_117@scope_229 $150; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_230 (Florida) is ineligible and was kept out of the rollout
    - ad_181@scope_229 secondary result was pending at the cutoff and was not treated as zero
- All checks passed.

### case_303 - pass

- Objective `cost_per_outcome` on `retained_eligible_stack_case_order`, budget $150, cutoff 2026-05-15, secondary `eligible_case_return_rate` <= 10%
- Decision: ad_33@scope_1225 $150; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1226 (Delhi NCR) is ineligible and was kept out of the rollout
    - ad-limit_669 takes effect after the cutoff and was ignored
    - ad-limit_672 takes effect after the cutoff and was ignored
- All checks passed.

### case_304 - pass

- Objective `net_value` on `retained_eligible_coastal_collection_order`, budget $155, cutoff 2026-06-19, secondary `coastal_collection_return_rate` <= 8%
- Decision: ad_123@scope_1227 $155; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1228 (Massachusetts) is ineligible and was kept out of the rollout
- All checks passed.

### case_305 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_kit_request`, budget $120, cutoff 2026-01-29, secondary `kit_eligibility_rejection_rate` <= 12%
- Decision: ad_213@scope_1229 $120; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1230 (Chicago) is ineligible and was kept out of the rollout
    - ad-limit_888 takes effect after the cutoff and was ignored
    - ad-limit_890 takes effect after the cutoff and was ignored
- All checks passed.

### case_306 - pass

- Objective `cost_per_outcome` on `eligible_attributed_first_app_open`, budget $140, cutoff 2026-09-19, secondary `install_eligibility_rejection_rate` <= 5%
- Decision: ad_63@scope_1232 $140; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1231 (designated area A) is ineligible and was kept out of the rollout
    - scope_1233 (designated area B) is ineligible and was kept out of the rollout
- All checks passed.

### case_307 - pass

- Objective `max_confirmed_outcomes` on `retained_eligible_fold8_switcher_order`, budget $160, cutoff 2026-03-26, secondary `eligible_fold8_return_rate` <= 10%
- Decision: ad_41@scope_480 $75, ad_42@scope_480 $85; $0 unallocated
- Evidence: 11 sources cited across 2 measured variants
- Traps caught: 1
    - scope_481 (Seoul) is ineligible and was kept out of the rollout
- All checks passed.

### case_308 - pass

- Objective `max_confirmed_outcomes` on `verified_first_sandbox_campaign_published`, budget $120, cutoff 2026-08-27, secondary `first_sandbox_publish_failure_rate` <= 10%
- Decision: ad_131@scope_482 $65, ad_132@scope_482 $55; $0 unallocated
- Evidence: 11 sources cited across 2 measured variants
- Traps caught: 1
    - scope_483 (Sydney) is ineligible and was kept out of the rollout
- All checks passed.

### case_309 - pass

- Objective `cost_per_outcome` on `first_completed_eligible_trade_in_estimate`, budget $155, cutoff 2026-11-08, secondary `invalid_estimate_rate` <= 8%
- Decision: ad_38@scope_484 $155; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_485 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_311 - pass

- Objective `cost_per_outcome` on `verified_first_sandbox_campaign_published`, budget $120, cutoff 2026-08-25, secondary `first_sandbox_publish_failure_rate` <= 10%
- Decision: ad_132@scope_486 $60; $60 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_312 - pass

- Objective `cost_per_outcome` on `fulfilled_featured_multipack_order`, budget $145, cutoff 2026-12-17, secondary `stock_related_cancellation_rate` <= 8%
- Decision: ad_67@scope_838 $145; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_839: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - ad-limit_270 takes effect after the cutoff and was ignored
- All checks passed.

### case_313 - pass

- Objective `cost_per_outcome` on `fulfilled_eligible_first_grocery_order`, budget $160, cutoff 2026-07-01, secondary `substitution_rate` <= 10%
- Decision: ad_81@scope_1403 $95, ad_82@scope_1404 $65; $0 unallocated
- Evidence: 14 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_532 takes effect after the cutoff and was ignored
- All checks passed.

### case_314 - pass

- Objective `cost_per_outcome` on `first_verified_assigned_workflow_after_install`, budget $130, cutoff 2026-11-15, secondary `workflow_verification_failure_rate` <= 12%
- Decision: ad_139@scope_1235 $130; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1234 (Northeast) is ineligible and was kept out of the rollout
    - scope_1236 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_315 - pass

- Objective `cost_per_outcome` on `retained_eligible_soundgear_clips_order`, budget $150, cutoff 2026-07-14, secondary `eligible_soundgear_clips_return_rate` <= 10%
- Decision: ad_117@scope_487 $150; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_316 - pass

- Objective `cost_per_outcome` on `unique_confirmed_intended_guide_download`, budget $140, cutoff 2026-02-21, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_25@scope_843 $140; $0 unallocated
- Evidence: 12 sources cited across 3 measured variants
- Unresolved at the cutoff:
    - scope_840: No spendable room in scope_840 for ad_24
    - scope_841: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - scope_842 (Canada) is ineligible and was kept out of the rollout
- All checks passed.

### case_317 - pass

- Objective `cost_per_outcome` on `four_distinct_lines_active_and_ports_complete`, budget $145, cutoff 2026-03-14, secondary `number_transfer_failure_rate` <= 10%
- Decision: ad_151@scope_148 $145; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_149 (Houston) is ineligible and was kept out of the rollout
- All checks passed.

### case_318 - pass

- Objective `cost_per_outcome` on `first_completed_eligible_trade_in_estimate`, budget $155, cutoff 2026-11-07, secondary `invalid_estimate_rate` <= 8%
- Decision: ad_154@scope_156 $155; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_157 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_319 - pass

- Objective `cost_per_outcome` on `first_completed_eligible_trade_in_estimate`, budget $155, cutoff 2026-11-04, secondary `invalid_estimate_rate` <= 8%
- Decision: ad_37@scope_1405 $92, ad_38@scope_1406 $63; $0 unallocated
- Evidence: 14 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_536 takes effect after the cutoff and was ignored
- All checks passed.

### case_320 - pass

- Objective `cost_per_outcome` on `retained_eligible_soundgear_clips_order`, budget $150, cutoff 2026-07-14, secondary `eligible_soundgear_clips_return_rate` <= 10%
- Decision: ad_117@scope_1407 $55, ad_118@scope_1408 $85; $10 unallocated
- Evidence: 14 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_540 takes effect after the cutoff and was ignored
- All checks passed.

### case_322 - pass

- Objective `cost_per_outcome` on `fulfilled_paid_featured_tiramisu_drink_order`, budget $135, cutoff 2026-07-26, secondary `paid_pickup_cancellation_rate` <= 8%
- Decision: ad_102@scope_488 $135; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_489 (Orange County) is ineligible and was kept out of the rollout
- All checks passed.

### case_323 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_kit_request`, budget $120, cutoff 2026-01-29, secondary `kit_eligibility_rejection_rate` <= 12%
- Decision: ad_01@scope_490 $120; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_491 (Toronto) is ineligible and was kept out of the rollout
- All checks passed.

### case_325 - pass

- Objective `cost_per_outcome` on `unique_confirmed_ai_factory_guide_download`, budget $120, cutoff 2026-08-23, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_46@scope_1238 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1237 (Northeast) is ineligible and was kept out of the rollout
    - scope_1239 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_326 - pass

- Objective `cost_per_outcome` on `first_confirmed_two_channel_cross_post`, budget $135, cutoff 2026-04-09, secondary `two_channel_publication_failure_rate` <= 12%
- Decision: ad_58@scope_1240 $135; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1241 (US Pacific) is ineligible and was kept out of the rollout
- All checks passed.

### case_327 - pass

- Objective `cost_per_outcome` on `first_paid_delivered_eligible_app_order`, budget $120, cutoff 2026-11-17, secondary `first_order_delivery_failure_rate` <= 10%
- Decision: ad_86@scope_492 $60; $60 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_328 - pass

- Objective `cost_per_outcome` on `retained_eligible_soundgear_clips_order`, budget $150, cutoff 2026-07-14, secondary `eligible_soundgear_clips_return_rate` <= 10%
- Decision: ad_117@scope_1409 $90, ad_118@scope_1410 $60; $0 unallocated
- Evidence: 14 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_544 takes effect after the cutoff and was ignored
- All checks passed.

### case_329 - pass

- Objective `cost_per_outcome` on `verified_eligible_in_store_purchase`, budget $150, cutoff 2026-05-21, secondary `invalid_campaign_code_rate` <= 10%
- Decision: ad_72@scope_493 $150; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_494: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - scope_495 (nonparticipating parlour catchment) is ineligible and was kept out of the rollout
- All checks passed.

### case_330 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_gift_claim`, budget $135, cutoff 2026-12-10, secondary `rejected_eligible_area_claim_rate` <= 8%
- Decision: ad_21@scope_848 $67, ad_23@scope_849 $35; $33 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_331 - pass

- Objective `cost_per_outcome` on `first_paid_delivered_eligible_app_order`, budget $120, cutoff 2026-11-21, secondary `first_order_delivery_failure_rate` <= 10%
- Decision: ad_85@scope_1243 $120; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1244 (Pune) is ineligible and was kept out of the rollout
- All checks passed.

### case_332 - pass

- Objective `cost_per_outcome` on `unique_confirmed_ai_factory_guide_download`, budget $120, cutoff 2026-08-19, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_46@scope_1411 $70, ad_47@scope_1412 $50; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - ad-limit_548 takes effect after the cutoff and was ignored
- All checks passed.

### case_333 - pass

- Objective `cost_per_outcome` on `verified_eligible_in_store_purchase`, budget $150, cutoff 2026-05-19, secondary `invalid_campaign_code_rate` <= 10%
- Decision: ad_72@scope_1413 $85, ad_71@scope_1414 $65; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - ad-limit_552 takes effect after the cutoff and was ignored
- All checks passed.

### case_334 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_gift_claim`, budget $135, cutoff 2026-12-10, secondary `rejected_eligible_area_claim_rate` <= 8%
- Decision: ad_23@scope_850 $67, ad_23@scope_851 $35; $33 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_335 - pass

- Objective `cost_per_outcome` on `retained_eligible_stack_case_order`, budget $150, cutoff 2026-05-14, secondary `eligible_case_return_rate` <= 10%
- Decision: ad_34@scope_853 $75; $75 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_852: No spendable room in scope_852 for ad_33 (Updated operations approval for compatible case models in serviceable pin codes. Availability is local and cannot be transferred.)
- Traps caught: 1
    - ad-limit_284 takes effect after the cutoff and was ignored
- All checks passed.

### case_336 - pass

- Objective `cost_per_outcome` on `eligible_attributed_first_app_open`, budget $140, cutoff 2026-09-19, secondary `install_eligibility_rejection_rate` <= 5%
- Decision: ad_63@scope_1246 $140; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1245 (designated area A) is ineligible and was kept out of the rollout
    - scope_1247 (designated area B) is ineligible and was kept out of the rollout
- All checks passed.

### case_337 - pass

- Objective `cost_per_outcome` on `unique_confirmed_intended_guide_download`, budget $140, cutoff 2026-02-21, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_149@scope_144 $140; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_145 (Canada) is ineligible and was kept out of the rollout
- All checks passed.

### case_339 - pass

- Objective `net_value` on `retained_eligible_playset_order`, budget $125, cutoff 2026-12-18, secondary `late_gift_delivery_rate` <= 8%
- Decision: ad_50@scope_498 $125; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_499 (Toronto) is ineligible and was kept out of the rollout
- All checks passed.

### case_340 - pass

- Objective `cost_per_outcome` on `verified_first_published_working_project`, budget $145, cutoff 2026-02-07, secondary `post_publish_verification_failure_rate` <= 10%
- Decision: ad_113@scope_854 $145; $0 unallocated
- Evidence: 13 sources cited across 4 measured variants
- Unresolved at the cutoff:
    - scope_855: No spendable room in scope_855 for ad_113 No spendable room in scope_855 for ad_114
- Traps caught: 1
    - scope_856 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_342 - pass

- Objective `cost_per_outcome` on `fulfilled_paid_featured_tiramisu_drink_order`, budget $135, cutoff 2026-07-25, secondary `paid_pickup_cancellation_rate` <= 8%
- Decision: ad_101@scope_860 $135; $0 unallocated
- Evidence: 13 sources cited across 4 measured variants
- Unresolved at the cutoff:
    - scope_859: No spendable room in scope_859 for ad_102 No spendable room in scope_859 for ad_101
- Traps caught: 1
    - scope_861 (Orange County) is ineligible and was kept out of the rollout
- All checks passed.

### case_343 - pass

- Objective `net_value` on `fulfilled_eligible_first_grocery_order`, budget $160, cutoff 2026-07-03, secondary `substitution_rate` <= 10%
- Decision: ad_82@scope_500 $160; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 2
    - scope_501 (Monterrey) is ineligible and was kept out of the rollout
    - ad-limit_756 takes effect after the cutoff and was ignored
- All checks passed.

### case_346 - pass

- Objective `net_value` on `retained_eligible_air_monarch_iv_order`, budget $125, cutoff 2026-09-25, secondary `eligible_air_monarch_iv_return_rate` <= 10%
- Decision: ad_93@scope_504 $125; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 2
    - scope_505 (São Paulo) is ineligible and was kept out of the rollout
    - ad-limit_753 takes effect after the cutoff and was ignored
- All checks passed.

### case_347 - pass

- Objective `cost_per_outcome` on `first_completed_eligible_trade_in_estimate`, budget $155, cutoff 2026-11-07, secondary `invalid_estimate_rate` <= 8%
- Decision: ad_155@scope_158 $155; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_159 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_348 - pass

- Objective `cost_per_outcome` on `retained_eligible_stack_case_order`, budget $150, cutoff 2026-05-13, secondary `eligible_case_return_rate` <= 10%
- Decision: ad_33@scope_506 $150; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_349 - pass

- Objective `cost_per_outcome` on `unique_confirmed_intended_guide_download`, budget $140, cutoff 2026-02-20, secondary `intended_audience_share_of_delivered_guides` >= 80%
- Decision: ad_25@scope_507 $140; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_508 (Berlin) is ineligible and was kept out of the rollout
- All checks passed.

### case_350 - pass

- Objective `cost_per_outcome` on `fulfilled_eligible_first_grocery_order`, budget $160, cutoff 2026-07-05, secondary `substitution_rate` <= 10%
- Decision: ad_81@scope_1249 $160; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1248 (Atlanta) is ineligible and was kept out of the rollout
    - scope_1250 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_351 - pass

- Objective `cost_per_outcome` on `first_completed_eligible_trade_in_estimate`, budget $155, cutoff 2026-11-07, secondary `invalid_estimate_rate` <= 8%
- Decision: ad_38@scope_865 $155; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_864 (California) is ineligible and was kept out of the rollout
    - scope_866 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_352 - pass

- Objective `cost_per_outcome` on `four_distinct_lines_active_and_ports_complete`, budget $215, cutoff 2026-03-11, secondary `number_transfer_failure_rate` <= 10%
- Decision: ad_28@scope_299 $69, ad_29@scope_300 $75; $71 unallocated
- Evidence: 13 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_29 takes effect after the cutoff and was ignored
- All checks passed.

### case_353 - pass

- Objective `cost_per_outcome` on `first_completed_assigned_test_mode_checkout`, budget $140, cutoff 2026-10-22, secondary `live_mode_misrouting_rate` <= 2%
- Decision: ad_107@scope_867 $70, ad_108@scope_868 $35; $35 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_354 - pass

- Objective `cost_per_outcome` on `attended_qualified_token_spend_demo`, budget $130, cutoff 2026-01-17, secondary `qualified_demo_no_show_rate` <= 20%
- Decision: ad_54@scope_1252 $130; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1251 (Northeast) is ineligible and was kept out of the rollout
    - scope_1253 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_355 - pass

- Objective `cost_per_outcome` on `first_verified_assigned_workflow_after_install`, budget $130, cutoff 2026-11-14, secondary `workflow_verification_failure_rate` <= 12%
- Decision: ad_187@scope_248 $130; $0 unallocated
- Evidence: 13 sources cited across 2 measured variants
- Traps caught: 1
    - scope_249 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_358 - pass

- Objective `cost_per_outcome` on `first_verified_assigned_workflow_after_install`, budget $130, cutoff 2026-11-13, secondary `correct_practice_org_share_of_workflow_starts` >= 82%
- Decision: ad_140@scope_509 $130; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_510 (Warsaw) is ineligible and was kept out of the rollout
- All checks passed.

### case_359 - pass

- Objective `cost_per_outcome` on `retained_eligible_soundgear_clips_order`, budget $150, cutoff 2026-07-18, secondary `eligible_soundgear_clips_return_rate` <= 10%
- Decision: ad_117@scope_1255 $150; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1256 (Florida) is ineligible and was kept out of the rollout
- All checks passed.

### case_360 - pass

- Objective `cost_per_outcome` on `fulfilled_featured_multipack_order`, budget $145, cutoff 2026-12-20, secondary `stock_related_cancellation_rate` <= 8%
- Decision: ad_68@scope_511 $145; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_512 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_361 - pass

- Objective `cost_per_outcome` on `first_paid_delivered_eligible_app_order`, budget $120, cutoff 2026-11-21, secondary `first_order_delivery_failure_rate` <= 10%
- Decision: ad_85@scope_513 $120; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_514 (Pune) is ineligible and was kept out of the rollout
- All checks passed.

### case_362 - pass

- Objective `cost_per_outcome` on `first_completed_eligible_trade_in_estimate`, budget $155, cutoff 2026-11-07, secondary `invalid_estimate_rate` <= 8%
- Decision: ad_37@scope_874 $155; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_875 (California) is ineligible and was kept out of the rollout
    - scope_876 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_364 - pass

- Objective `net_value` on `retained_eligible_coastal_collection_order`, budget $155, cutoff 2026-06-21, secondary `coastal_collection_return_rate` <= 8%
- Decision: ad_123@scope_1258 $155; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1257 (New York) is ineligible and was kept out of the rollout
    - scope_1259 (Massachusetts) is ineligible and was kept out of the rollout
- All checks passed.

### case_365 - pass

- Objective `cost_per_outcome` on `retained_order_with_featured_creme_bar`, budget $160, cutoff 2026-05-06, secondary `featured_bar_substitution_rate` <= 10%
- Decision: ad_127@scope_877 $160; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_878: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - ad-limit_298 takes effect after the cutoff and was ignored
- All checks passed.

### case_366 - pass

- Objective `cost_per_outcome` on `four_distinct_lines_active_and_ports_complete`, budget $145, cutoff 2026-03-11, secondary `number_transfer_failure_rate` <= 10%
- Decision: ad_29@scope_517 $72; $73 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 1
    - scope_518 (Houston) is ineligible and was kept out of the rollout
- All checks passed.

### case_367 - pass

- Objective `cost_per_outcome` on `first_fulfilled_attributed_app_order`, budget $130, cutoff 2026-06-03, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_12@scope_880 $65; $65 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_879: No spendable room in scope_879 for ad_13 (Updated operations approval for participating store pickup slots. Availability is local and cannot be transferred.)
- Traps caught: 1
    - ad-limit_302 takes effect after the cutoff and was ignored
- All checks passed.

### case_370 - pass

- Objective `cost_per_outcome` on `retained_eligible_fold8_switcher_order`, budget $160, cutoff 2026-03-25, secondary `eligible_fold8_return_rate` <= 10%
- Decision: ad_42@scope_884 $80; $80 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_883: No spendable room in scope_883 for ad_41 (Updated operations approval for inventory for eligible Fold8 switchers. Availability is local and cannot be transferred.)
- Traps caught: 1
    - ad-limit_310 takes effect after the cutoff and was ignored
- All checks passed.

### case_371 - pass

- Objective `cost_per_outcome` on `attended_eligible_kangoo_e_tech_test_drive`, budget $155, cutoff 2026-04-26, secondary `dealer_no_show_rate` <= 18%
- Decision: ad_75@scope_1261 $155; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1262 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_372 - pass

- Objective `cost_per_outcome` on `retained_eligible_soundgear_clips_order`, budget $150, cutoff 2026-07-17, secondary `eligible_soundgear_clips_return_rate` <= 10%
- Decision: ad_118@scope_886 $150; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_885 (California) is ineligible and was kept out of the rollout
    - scope_887 (Florida) is ineligible and was kept out of the rollout
- All checks passed.

### case_374 - pass

- Objective `cost_per_outcome` on `retained_eligible_stack_case_order`, budget $207, cutoff 2026-05-13, secondary `eligible_case_return_rate` <= 10%
- Decision: ad_33@scope_305 $88, ad_34@scope_306 $82; $37 unallocated
- Evidence: 13 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_38 takes effect after the cutoff and was ignored
- All checks passed.

### case_375 - pass

- Objective `cost_per_outcome` on `verified_first_published_working_project`, budget $145, cutoff 2026-02-04, secondary `post_publish_verification_failure_rate` <= 10%
- Decision: ad_113@scope_1415 $82, ad_114@scope_1416 $63; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - ad-limit_556 takes effect after the cutoff and was ignored
- All checks passed.

### case_376 - pass

- Objective `cost_per_outcome` on `first_completed_assigned_test_mode_checkout`, budget $140, cutoff 2026-10-23, secondary `live_mode_misrouting_rate` <= 2%
- Decision: ad_205@scope_1263 $140; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1264 (US Pacific) is ineligible and was kept out of the rollout
    - ad-limit_840 takes effect after the cutoff and was ignored
    - ad-limit_842 takes effect after the cutoff and was ignored
- All checks passed.

### case_377 - pass

- Objective `cost_per_outcome` on `first_fulfilled_attributed_app_order`, budget $130, cutoff 2026-06-06, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_13@scope_1266 $130; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1267 (Boston) is ineligible and was kept out of the rollout
- All checks passed.

### case_378 - pass

- Objective `cost_per_outcome` on `fulfilled_paid_featured_tiramisu_drink_order`, budget $135, cutoff 2026-07-25, secondary `paid_pickup_cancellation_rate` <= 8%
- Decision: ad_175@scope_215 $135; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_216 (Orange County) is ineligible and was kept out of the rollout
- All checks passed.

### case_379 - pass

- Objective `cost_per_outcome` on `first_submitted_review_of_passing_agent_change`, budget $125, cutoff 2026-10-08, secondary `first_exercise_test_failure_rate` <= 12%
- Decision: ad_207@scope_1268 $125; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1269 (West Coast) is ineligible and was kept out of the rollout
    - ad-limit_858 takes effect after the cutoff and was ignored
    - ad-limit_860 takes effect after the cutoff and was ignored
- All checks passed.

### case_380 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_gift_claim`, budget $135, cutoff 2026-12-11, secondary `approved_poster_share_of_qr_entries` >= 85%
- Decision: ad_21@scope_521 $135; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_522 (Dublin) is ineligible and was kept out of the rollout
- All checks passed.

### case_382 - pass

- Objective `cost_per_outcome` on `first_completed_assigned_test_mode_checkout`, budget $140, cutoff 2026-10-23, secondary `first_attempt_assigned_test_link_share` >= 95%
- Decision: ad_107@scope_525 $140; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_526 (São Paulo) is ineligible and was kept out of the rollout
- All checks passed.

### case_383 - pass

- Objective `cost_per_outcome` on `first_paid_delivered_eligible_app_order`, budget $120, cutoff 2026-11-17, secondary `first_order_delivery_failure_rate` <= 10%
- Decision: ad_85@scope_1417 $70, ad_86@scope_1418 $50; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - ad-limit_560 takes effect after the cutoff and was ignored
- All checks passed.

### case_384 - pass

- Objective `cost_per_outcome` on `retained_eligible_air_monarch_iv_order`, budget $125, cutoff 2026-09-27, secondary `eligible_air_monarch_iv_return_rate` <= 10%
- Decision: ad_92@scope_1271 $125; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1272 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_385 - pass

- Objective `cost_per_outcome` on `fulfilled_first_app_order_from_new_install`, budget $130, cutoff 2026-10-15, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_98@scope_891 $65; $65 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_890: No spendable room in scope_890 for ad_97 (Updated operations approval for eligible first-order stock while drop is live. Availability is local and cannot be transferred.)
- Traps caught: 1
    - ad-limit_316 takes effect after the cutoff and was ignored
- All checks passed.

### case_386 - pass

- Objective `cost_per_outcome` on `first_completed_assigned_test_mode_checkout`, budget $140, cutoff 2026-10-21, secondary `live_mode_misrouting_rate` <= 2%
- Decision: ad_107@scope_1419 $80, ad_108@scope_1420 $60; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - ad-limit_564 takes effect after the cutoff and was ignored
- All checks passed.

### case_387 - pass

- Objective `cost_per_outcome` on `fulfilled_eligible_first_grocery_order`, budget $160, cutoff 2026-07-04, secondary `substitution_rate` <= 10%
- Decision: ad_81@scope_892 $160; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_893 (Atlanta) is ineligible and was kept out of the rollout
    - scope_894 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_388 - pass

- Objective `cost_per_outcome` on `first_paid_delivered_eligible_app_order`, budget $120, cutoff 2026-11-19, secondary `first_order_delivery_failure_rate` <= 10%
- Decision: ad_216@scope_1273 $120; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1274 (Pune) is ineligible and was kept out of the rollout
    - ad-limit_912 takes effect after the cutoff and was ignored
    - ad-limit_914 takes effect after the cutoff and was ignored
- All checks passed.

### case_389 - pass

- Objective `cost_per_outcome` on `attended_qualified_token_spend_demo`, budget $130, cutoff 2026-01-15, secondary `target_company_share_of_booked_demos` >= 75%
- Decision: ad_54@scope_527 $130; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_528 (Singapore) is ineligible and was kept out of the rollout
- All checks passed.

### case_390 - pass

- Objective `cost_per_outcome` on `retained_eligible_soundgear_clips_order`, budget $150, cutoff 2026-07-14, secondary `eligible_soundgear_clips_return_rate` <= 10%
- Decision: ad_118@scope_529 $75; $75 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_391 - pass

- Objective `cost_per_outcome` on `fulfilled_eligible_first_grocery_order`, budget $160, cutoff 2026-07-03, secondary `substitution_rate` <= 10%
- Decision: ad_220@scope_1275 $160; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1276 (Chicago) is ineligible and was kept out of the rollout
    - ad-limit_936 takes effect after the cutoff and was ignored
    - ad-limit_938 takes effect after the cutoff and was ignored
- All checks passed.

### case_392 - pass

- Objective `cost_per_outcome` on `unique_confirmed_intended_guide_download`, budget $140, cutoff 2026-02-18, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_24@scope_1421 $80, ad_25@scope_1422 $60; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - ad-limit_568 takes effect after the cutoff and was ignored
- All checks passed.

### case_393 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_kit_request`, budget $120, cutoff 2026-01-30, secondary `kit_eligibility_rejection_rate` <= 12%
- Decision: ad_144@scope_129 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_130 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_394 - pass

- Objective `cost_per_outcome` on `first_fulfilled_attributed_app_order`, budget $130, cutoff 2026-06-05, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_193@scope_896 $130; $0 unallocated
- Evidence: 13 sources cited across 2 measured variants
- Traps caught: 4
    - scope_895 (Seattle) is ineligible and was kept out of the rollout
    - scope_897 (Boston) is ineligible and was kept out of the rollout
    - ad-limit_774 takes effect after the cutoff and was ignored
- All checks passed.

### case_395 - pass

- Objective `cost_per_outcome` on `first_paid_delivered_eligible_app_order`, budget $120, cutoff 2026-11-21, secondary `first_order_delivery_failure_rate` <= 10%
- Decision: ad_86@scope_530 $120; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_531 (Pune) is ineligible and was kept out of the rollout
- All checks passed.

### case_396 - pass

- Objective `cost_per_outcome` on `unique_confirmed_ai_factory_guide_download`, budget $120, cutoff 2026-08-20, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_46@scope_898 $60, ad_47@scope_899 $35; $25 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_397 - pass

- Objective `cost_per_outcome` on `retained_order_with_featured_creme_bar`, budget $160, cutoff 2026-05-07, secondary `featured_bar_substitution_rate` <= 10%
- Decision: ad_208@scope_1277 $160; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1278 (Midwest) is ineligible and was kept out of the rollout
    - ad-limit_870 takes effect after the cutoff and was ignored
    - ad-limit_872 takes effect after the cutoff and was ignored
- All checks passed.

### case_398 - pass

- Objective `cost_per_outcome` on `first_submitted_review_of_passing_agent_change`, budget $125, cutoff 2026-10-07, secondary `first_exercise_test_failure_rate` <= 12%
- Decision: ad_135@scope_900 $125; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_901: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - ad-limit_322 takes effect after the cutoff and was ignored
- All checks passed.

### case_399 - pass

- Objective `net_value` on `retained_eligible_coastal_collection_order`, budget $155, cutoff 2026-06-20, secondary `coastal_collection_return_rate` <= 8%
- Decision: ad_123@scope_233 $155; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_234 (Massachusetts) is ineligible and was kept out of the rollout
    - ad_182@scope_233 secondary result was pending at the cutoff and was not treated as zero
- All checks passed.

### case_400 - pass

- Objective `cost_per_outcome` on `unique_confirmed_ai_factory_guide_download`, budget $120, cutoff 2026-08-20, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_46@scope_902 $120; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_903: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - ad-limit_326 takes effect after the cutoff and was ignored
- All checks passed.

### case_401 - pass

- Objective `cost_per_outcome` on `unique_confirmed_ai_factory_guide_download`, budget $120, cutoff 2026-08-19, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_46@scope_1423 $70, ad_47@scope_1424 $50; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - ad-limit_572 takes effect after the cutoff and was ignored
- All checks passed.

### case_402 - pass

- Objective `cost_per_outcome` on `fulfilled_featured_multipack_order`, budget $145, cutoff 2026-12-16, secondary `stock_related_cancellation_rate` <= 8%
- Decision: ad_67@scope_1425 $52, ad_68@scope_1426 $83; $10 unallocated
- Evidence: 14 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_576 takes effect after the cutoff and was ignored
- All checks passed.

### case_404 - pass

- Objective `cost_per_outcome` on `fulfilled_featured_multipack_order`, budget $145, cutoff 2026-12-16, secondary `stock_related_cancellation_rate` <= 8%
- Decision: ad_67@scope_1427 $87, ad_68@scope_1428 $58; $0 unallocated
- Evidence: 14 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_580 takes effect after the cutoff and was ignored
- All checks passed.

### case_406 - pass

- Objective `cost_per_outcome` on `verified_first_published_working_project`, budget $145, cutoff 2026-02-04, secondary `post_publish_verification_failure_rate` <= 10%
- Decision: ad_114@scope_534 $72; $73 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 1
    - scope_535 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_407 - pass

- Objective `net_value` on `retained_eligible_playset_order`, budget $125, cutoff 2026-12-18, secondary `late_gift_delivery_rate` <= 8%
- Decision: ad_50@scope_1279 $125; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1280 (Midwest) is ineligible and was kept out of the rollout
- All checks passed.

### case_408 - pass

- Objective `cost_per_outcome` on `verified_first_published_working_project`, budget $145, cutoff 2026-02-08, secondary `post_publish_verification_failure_rate` <= 10%
- Decision: ad_114@scope_536 $145; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_537 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_409 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_kit_request`, budget $120, cutoff 2026-01-29, secondary `kit_eligibility_rejection_rate` <= 12%
- Decision: ad_213@scope_1281 $120; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1282 (Chicago) is ineligible and was kept out of the rollout
    - ad-limit_894 takes effect after the cutoff and was ignored
    - ad-limit_896 takes effect after the cutoff and was ignored
- All checks passed.

### case_411 - pass

- Objective `cost_per_outcome` on `first_paid_delivered_eligible_app_order`, budget $120, cutoff 2026-11-20, secondary `first_order_delivery_failure_rate` <= 10%
- Decision: ad_171@scope_202 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_203 (Pune) is ineligible and was kept out of the rollout
- All checks passed.

### case_412 - pass

- Objective `cost_per_outcome` on `first_fulfilled_attributed_app_order`, budget $130, cutoff 2026-06-05, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_146@scope_135 $130; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - scope_136 (Boston) is ineligible and was kept out of the rollout
- All checks passed.

### case_413 - pass

- Objective `cost_per_outcome` on `retained_order_with_featured_creme_bar`, budget $160, cutoff 2026-05-09, secondary `featured_bar_substitution_rate` <= 10%
- Decision: ad_127@scope_1284 $160; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1283 (Northeast) is ineligible and was kept out of the rollout
    - scope_1285 (Midwest) is ineligible and was kept out of the rollout
- All checks passed.

### case_414 - pass

- Objective `cost_per_outcome` on `retained_eligible_air_monarch_iv_order`, budget $184, cutoff 2026-09-23, secondary `eligible_air_monarch_iv_return_rate` <= 10%
- Decision: ad_92@scope_321 $73, ad_93@scope_322 $70; $41 unallocated
- Evidence: 13 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_62 takes effect after the cutoff and was ignored
- All checks passed.

### case_415 - pass

- Objective `cost_per_outcome` on `fulfilled_featured_multipack_order`, budget $145, cutoff 2026-12-19, secondary `stock_related_cancellation_rate` <= 8%
- Decision: ad_166@scope_185 $145; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_186 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_416 - pass

- Objective `cost_per_outcome` on `first_completed_assigned_test_mode_checkout`, budget $140, cutoff 2026-10-21, secondary `live_mode_misrouting_rate` <= 2%
- Decision: ad_107@scope_1429 $80, ad_108@scope_1430 $60; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - ad-limit_584 takes effect after the cutoff and was ignored
- All checks passed.

### case_417 - pass

- Objective `cost_per_outcome` on `unique_confirmed_intended_guide_download`, budget $140, cutoff 2026-02-22, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_24@scope_540 $140; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_541 (Canada) is ineligible and was kept out of the rollout
- All checks passed.

### case_418 - pass

- Objective `cost_per_outcome` on `verified_eligible_in_store_purchase`, budget $150, cutoff 2026-05-19, secondary `invalid_campaign_code_rate` <= 10%
- Decision: ad_72@scope_542 $150; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_543: The budget was taken by placements that rank better on the client's objective.
- All checks passed.

### case_419 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_kit_request`, budget $120, cutoff 2026-01-28, secondary `kit_eligibility_rejection_rate` <= 12%
- Decision: ad_01@scope_906 $60, ad_05@scope_907 $35; $25 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_421 - pass

- Objective `cost_per_outcome` on `unique_confirmed_intended_guide_download`, budget $140, cutoff 2026-02-18, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_24@scope_546 $140; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_422 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_kit_request`, budget $120, cutoff 2026-01-27, secondary `kit_eligibility_rejection_rate` <= 12%
- Decision: ad_01@scope_547 $120; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_423 - pass

- Objective `cost_per_outcome` on `eligible_attributed_first_app_open`, budget $140, cutoff 2026-09-16, secondary `install_eligibility_rejection_rate` <= 5%
- Decision: ad_64@scope_909 $70; $70 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_908: No spendable room in scope_908 for ad_63 (Updated operations approval for campaign delivery in eligible adult exercise areas. Availability is local and cannot be transferred.)
- Traps caught: 1
    - ad-limit_336 takes effect after the cutoff and was ignored
- All checks passed.

### case_424 - pass

- Objective `cost_per_outcome` on `unique_confirmed_ai_factory_guide_download`, budget $120, cutoff 2026-08-22, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_157@scope_165 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_166 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_425 - pass

- Objective `cost_per_outcome` on `fulfilled_first_app_order_from_new_install`, budget $130, cutoff 2026-10-18, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_97@scope_1287 $130; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1286 (Colorado) is ineligible and was kept out of the rollout
    - scope_1288 (Texas) is ineligible and was kept out of the rollout
- All checks passed.

### case_426 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_gift_claim`, budget $181, cutoff 2026-12-09, secondary `rejected_eligible_area_claim_rate` <= 8%
- Decision: ad_21@scope_297 $58, ad_23@scope_298 $77; $46 unallocated
- Evidence: 12 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_26 takes effect after the cutoff and was ignored
- All checks passed.

### case_427 - pass

- Objective `cost_per_outcome` on `first_submitted_review_of_passing_agent_change`, budget $125, cutoff 2026-10-09, secondary `first_exercise_test_failure_rate` <= 12%
- Decision: ad_185@scope_244 $125; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_245 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_429 - pass

- Objective `cost_per_outcome` on `first_completed_assigned_test_mode_checkout`, budget $140, cutoff 2026-10-23, secondary `first_attempt_assigned_test_link_share` >= 94%
- Decision: nothing funded; $140 unallocated
- Evidence: 7 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_548: ad_107 records 93% first_attempt_assigned_test_link_share against a limit of >= 94%. ad_108 records 92% first_attempt_assigned_test_link_share against a limit of >= 94%.
- Traps caught: 1
    - scope_549 (São Paulo) is ineligible and was kept out of the rollout
- All checks passed.

### case_430 - pass

- Objective `cost_per_outcome` on `fulfilled_featured_multipack_order`, budget $145, cutoff 2026-12-17, secondary `stock_related_cancellation_rate` <= 8%
- Decision: ad_67@scope_913 $72, ad_68@scope_914 $35; $38 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_431 - pass

- Objective `cost_per_outcome` on `unique_confirmed_intended_guide_download`, budget $140, cutoff 2026-02-20, secondary `intended_audience_share_of_delivered_guides` >= 84%
- Decision: ad_24@scope_550 $140; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_551 (Berlin) is ineligible and was kept out of the rollout
- All checks passed.

### case_432 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_gift_claim`, budget $135, cutoff 2026-12-09, secondary `rejected_eligible_area_claim_rate` <= 8%
- Decision: ad_23@scope_552 $67; $68 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 1
    - scope_553 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_433 - pass

- Objective `cost_per_outcome` on `unique_confirmed_intended_guide_download`, budget $140, cutoff 2026-02-22, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_24@scope_253 $110; $30 unallocated
- Evidence: 9 sources cited across 1 measured variants
- Traps caught: 4
    - scope_254 (United States) is ineligible and was kept out of the rollout
    - scope_255 (United States) is ineligible and was kept out of the rollout
    - scope_256 (Canada) is ineligible and was kept out of the rollout
- All checks passed.

### case_434 - pass

- Objective `cost_per_outcome` on `eligible_attributed_first_app_open`, budget $140, cutoff 2026-09-18, secondary `install_eligibility_rejection_rate` <= 5%
- Decision: ad_64@scope_918 $140; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_916: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 2
    - scope_915 (designated area A) is ineligible and was kept out of the rollout
    - scope_917 (designated area B) is ineligible and was kept out of the rollout
- All checks passed.

### case_435 - pass

- Objective `cost_per_outcome` on `fulfilled_eligible_first_grocery_order`, budget $160, cutoff 2026-07-03, secondary `substitution_rate` <= 10%
- Decision: ad_220@scope_1289 $160; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1290 (Chicago) is ineligible and was kept out of the rollout
    - ad-limit_942 takes effect after the cutoff and was ignored
    - ad-limit_944 takes effect after the cutoff and was ignored
- All checks passed.

### case_436 - pass

- Objective `cost_per_outcome` on `fulfilled_featured_multipack_order`, budget $145, cutoff 2026-12-17, secondary `stock_related_cancellation_rate` <= 8%
- Decision: ad_68@scope_920 $72; $73 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_919: No spendable room in scope_919 for ad_67 (Updated operations approval for featured multipacks in the local fulfillment window. Availability is local and cannot be transferred.)
- Traps caught: 1
    - ad-limit_342 takes effect after the cutoff and was ignored
- All checks passed.

### case_437 - pass

- Objective `cost_per_outcome` on `retained_order_with_featured_creme_bar`, budget $160, cutoff 2026-05-08, secondary `featured_bar_substitution_rate` <= 10%
- Decision: ad_127@scope_237 $160; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_238 (Midwest) is ineligible and was kept out of the rollout
    - ad_183@scope_237 secondary result was pending at the cutoff and was not treated as zero
- All checks passed.

### case_438 - pass

- Objective `cost_per_outcome` on `first_confirmed_two_channel_cross_post`, budget $135, cutoff 2026-04-10, secondary `two_channel_publication_failure_rate` <= 12%
- Decision: ad_163@scope_179 $135; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_180 (US Pacific) is ineligible and was kept out of the rollout
- All checks passed.

### case_440 - pass

- Objective `max_confirmed_outcomes` on `four_distinct_lines_active_and_ports_complete`, budget $145, cutoff 2026-03-13, secondary `number_transfer_failure_rate` <= 10%
- Decision: ad_28@scope_556 $65, ad_29@scope_556 $80; $0 unallocated
- Evidence: 11 sources cited across 2 measured variants
- Traps caught: 1
    - scope_557 (Monterrey) is ineligible and was kept out of the rollout
- All checks passed.

### case_441 - pass

- Objective `cost_per_outcome` on `unique_confirmed_ai_factory_guide_download`, budget $120, cutoff 2026-08-20, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_47@scope_921 $60, ad_47@scope_922 $35; $25 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_442 - pass

- Objective `max_confirmed_outcomes` on `first_fulfilled_attributed_app_order`, budget $120, cutoff 2026-06-02, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_13@scope_293 $62, ad_12@scope_294 $58; $0 unallocated
- Evidence: 12 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_20 takes effect after the cutoff and was ignored
- All checks passed.

### case_443 - pass

- Objective `cost_per_outcome` on `eligible_attributed_first_app_open`, budget $140, cutoff 2026-09-16, secondary `install_eligibility_rejection_rate` <= 5%
- Decision: ad_63@scope_923 $140; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_924: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - ad-limit_348 takes effect after the cutoff and was ignored
- All checks passed.

### case_444 - pass

- Objective `cost_per_outcome` on `first_paid_delivered_eligible_app_order`, budget $120, cutoff 2026-11-18, secondary `first_order_delivery_failure_rate` <= 10%
- Decision: ad_85@scope_925 $60, ad_86@scope_926 $35; $25 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_446 - pass

- Objective `cost_per_outcome` on `fulfilled_paid_featured_tiramisu_drink_order`, budget $176, cutoff 2026-07-22, secondary `paid_pickup_cancellation_rate` <= 8%
- Decision: ad_102@scope_323 $51, ad_101@scope_324 $71; $54 unallocated
- Evidence: 13 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_65 takes effect after the cutoff and was ignored
- All checks passed.

### case_447 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_kit_request`, budget $120, cutoff 2026-01-30, secondary `kit_eligibility_rejection_rate` <= 12%
- Decision: ad_05@scope_930 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_929 (New York City) is ineligible and was kept out of the rollout
    - scope_931 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_448 - pass

- Objective `cost_per_outcome` on `fulfilled_first_app_order_from_new_install`, budget $130, cutoff 2026-10-18, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_97@scope_1292 $130; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1291 (Colorado) is ineligible and was kept out of the rollout
    - scope_1293 (Texas) is ineligible and was kept out of the rollout
- All checks passed.

### case_449 - pass

- Objective `cost_per_outcome` on `retained_eligible_air_monarch_iv_order`, budget $125, cutoff 2026-09-26, secondary `eligible_air_monarch_iv_return_rate` <= 10%
- Decision: ad_173@scope_206 $125; $0 unallocated
- Evidence: 13 sources cited across 2 measured variants
- Traps caught: 1
    - scope_207 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_450 - pass

- Objective `cost_per_outcome` on `retained_order_with_featured_creme_bar`, budget $160, cutoff 2026-05-08, secondary `featured_bar_substitution_rate` <= 10%
- Decision: ad_128@scope_933 $160; $0 unallocated
- Evidence: 13 sources cited across 4 measured variants
- Unresolved at the cutoff:
    - scope_932: No spendable room in scope_932 for ad_127 No spendable room in scope_932 for ad_128
- Traps caught: 1
    - scope_934 (Midwest) is ineligible and was kept out of the rollout
- All checks passed.

### case_451 - pass

- Objective `net_value` on `retained_eligible_playset_order`, budget $125, cutoff 2026-12-18, secondary `late_gift_delivery_rate` <= 8%
- Decision: ad_50@scope_1294 $125; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1295 (Midwest) is ineligible and was kept out of the rollout
- All checks passed.

### case_452 - pass

- Objective `cost_per_outcome` on `verified_eligible_in_store_purchase`, budget $150, cutoff 2026-05-21, secondary `invalid_campaign_code_rate` <= 10%
- Decision: ad_71@scope_1296 $150; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_1297: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - scope_1298 (Nashik) is ineligible and was kept out of the rollout
- All checks passed.

### case_453 - pass

- Objective `cost_per_outcome` on `fulfilled_first_app_order_from_new_install`, budget $130, cutoff 2026-10-18, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_98@scope_558 $130; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_559 (Texas) is ineligible and was kept out of the rollout
- All checks passed.

### case_454 - pass

- Objective `cost_per_outcome` on `first_completed_eligible_trade_in_estimate`, budget $155, cutoff 2026-11-06, secondary `invalid_estimate_rate` <= 8%
- Decision: ad_215@scope_1299 $155; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1300 (New York) is ineligible and was kept out of the rollout
    - ad-limit_906 takes effect after the cutoff and was ignored
    - ad-limit_908 takes effect after the cutoff and was ignored
- All checks passed.

### case_455 - pass

- Objective `cost_per_outcome` on `first_paid_delivered_eligible_app_order`, budget $120, cutoff 2026-11-19, secondary `first_order_delivery_failure_rate` <= 10%
- Decision: ad_216@scope_1301 $120; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1302 (Pune) is ineligible and was kept out of the rollout
    - ad-limit_918 takes effect after the cutoff and was ignored
    - ad-limit_920 takes effect after the cutoff and was ignored
- All checks passed.

### case_456 - pass

- Objective `cost_per_outcome` on `retained_eligible_fold8_switcher_order`, budget $160, cutoff 2026-03-26, secondary `eligible_fold8_return_rate` <= 10%
- Decision: ad_195@scope_1303 $160; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1304 (Texas) is ineligible and was kept out of the rollout
    - ad-limit_786 takes effect after the cutoff and was ignored
    - ad-limit_788 takes effect after the cutoff and was ignored
- All checks passed.

### case_457 - pass

- Objective `cost_per_outcome` on `verified_eligible_in_store_purchase`, budget $150, cutoff 2026-05-22, secondary `invalid_campaign_code_rate` <= 10%
- Decision: ad_167@scope_189 $150; $0 unallocated
- Evidence: 14 sources cited across 2 measured variants
- Traps caught: 1
    - scope_190 (Parbhani) is ineligible and was kept out of the rollout
- All checks passed.

### case_458 - pass

- Objective `net_value` on `retained_eligible_playset_order`, budget $125, cutoff 2026-12-19, secondary `late_gift_delivery_rate` <= 8%
- Decision: ad_159@scope_169 $125; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_170 (Midwest) is ineligible and was kept out of the rollout
- All checks passed.

### case_459 - pass

- Objective `cost_per_outcome` on `unique_confirmed_intended_guide_download`, budget $140, cutoff 2026-02-22, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_24@scope_1306 $110; $30 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1305 (United States) is ineligible and was kept out of the rollout
    - scope_1307 (Canada) is ineligible and was kept out of the rollout
    - ad-limit_702 takes effect after the cutoff and was ignored
- All checks passed.

### case_460 - pass

- Objective `net_value` on `retained_eligible_coastal_collection_order`, budget $155, cutoff 2026-06-20, secondary `coastal_collection_return_rate` <= 8%
- Decision: ad_123@scope_935 $155; $0 unallocated
- Evidence: 13 sources cited across 4 measured variants
- Unresolved at the cutoff:
    - scope_936: No spendable room in scope_936 for ad_123 No spendable room in scope_936 for ad_124
- Traps caught: 1
    - scope_937 (Massachusetts) is ineligible and was kept out of the rollout
- All checks passed.

### case_461 - pass

- Objective `cost_per_outcome` on `fulfilled_first_app_order_from_new_install`, budget $130, cutoff 2026-10-18, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_97@scope_560 $130; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_561 (Texas) is ineligible and was kept out of the rollout
- All checks passed.

### case_462 - pass

- Objective `max_confirmed_outcomes` on `net_fulfilled_featured_apple_unit`, budget $125, cutoff 2026-12-17, secondary `late_gift_fulfillment_rate` <= 6%
- Decision: ad_11@scope_939 $62; $63 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_938: No spendable room in scope_938 for ad_09 (Updated operations approval for eligible SKU units with a holiday pickup promise. Availability is local and cannot be transferred.)
- Traps caught: 1
    - ad-limit_356 takes effect after the cutoff and was ignored
- All checks passed.

### case_463 - pass

- Objective `cost_per_outcome` on `retained_eligible_air_monarch_iv_order`, budget $125, cutoff 2026-09-24, secondary `eligible_air_monarch_iv_return_rate` <= 10%
- Decision: ad_92@scope_940 $62, ad_93@scope_941 $35; $28 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_464 - pass

- Objective `max_confirmed_outcomes` on `net_fulfilled_featured_apple_unit`, budget $125, cutoff 2026-12-19, secondary `late_gift_fulfillment_rate` <= 6%
- Decision: ad_11@scope_943 $125; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_942 (Twin Cities) is ineligible and was kept out of the rollout
    - scope_944 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_465 - pass

- Objective `cost_per_outcome` on `first_completed_eligible_trade_in_estimate`, budget $155, cutoff 2026-11-04, secondary `invalid_estimate_rate` <= 8%
- Decision: ad_37@scope_1431 $57, ad_38@scope_1432 $88; $10 unallocated
- Evidence: 14 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_588 takes effect after the cutoff and was ignored
- All checks passed.

### case_466 - pass

- Objective `max_confirmed_outcomes` on `net_fulfilled_featured_apple_unit`, budget $125, cutoff 2026-12-20, secondary `late_gift_fulfillment_rate` <= 6%
- Decision: ad_11@scope_562 $125; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_563 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_467 - pass

- Objective `cost_per_outcome` on `first_fulfilled_attributed_app_order`, budget $130, cutoff 2026-06-03, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_13@scope_945 $130; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_946: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - ad-limit_362 takes effect after the cutoff and was ignored
- All checks passed.

### case_468 - pass

- Objective `net_value` on `retained_eligible_coastal_collection_order`, budget $155, cutoff 2026-06-18, secondary `coastal_collection_return_rate` <= 8%
- Decision: ad_123@scope_947 $155; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_948: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - ad-limit_366 takes effect after the cutoff and was ignored
- All checks passed.

### case_469 - pass

- Objective `cost_per_outcome` on `first_completed_eligible_trade_in_estimate`, budget $155, cutoff 2026-11-08, secondary `invalid_estimate_rate` <= 8%
- Decision: ad_37@scope_1309 $155; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1308 (California) is ineligible and was kept out of the rollout
    - scope_1310 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_470 - pass

- Objective `net_value` on `fulfilled_paid_featured_tiramisu_drink_order`, budget $135, cutoff 2026-07-24, secondary `paid_pickup_cancellation_rate` <= 8%
- Decision: nothing funded; $135 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_564: ad_102 projects $-44.00 of net value, which is not positive, so the reservation is not worth taking. ad_101 projects $-35.25 of net value, which is not positive, so the reservation is not worth taking.
- Traps caught: 2
    - scope_565 (Ho Chi Minh City) is ineligible and was kept out of the rollout
    - ad-limit_741 takes effect after the cutoff and was ignored
- All checks passed.

### case_471 - pass

- Objective `cost_per_outcome` on `retained_eligible_stack_case_order`, budget $150, cutoff 2026-05-16, secondary `eligible_case_return_rate` <= 10%
- Decision: ad_153@scope_152 $150; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_153 (Delhi NCR) is ineligible and was kept out of the rollout
- All checks passed.

### case_472 - pass

- Objective `net_value` on `retained_eligible_playset_order`, budget $125, cutoff 2026-12-17, secondary `late_gift_delivery_rate` <= 8%
- Decision: ad_51@scope_949 $62, ad_51@scope_950 $35; $28 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_473 - pass

- Objective `cost_per_outcome` on `first_completed_eligible_trade_in_estimate`, budget $155, cutoff 2026-11-05, secondary `invalid_estimate_rate` <= 8%
- Decision: ad_38@scope_952 $77; $78 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_951: No spendable room in scope_951 for ad_37 (Updated operations approval for supported trade-in devices before the price list changes. Availability is local and cannot be transferred.)
- Traps caught: 1
    - ad-limit_372 takes effect after the cutoff and was ignored
- All checks passed.

### case_474 - pass

- Objective `net_value` on `retained_eligible_coastal_collection_order`, budget $155, cutoff 2026-06-20, secondary `coastal_collection_return_rate` <= 8%
- Decision: ad_182@scope_231 $155; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_232 (Massachusetts) is ineligible and was kept out of the rollout
- All checks passed.

### case_477 - pass

- Objective `max_confirmed_outcomes` on `first_fulfilled_attributed_app_order`, budget $130, cutoff 2026-06-04, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_12@scope_568 $73, ad_13@scope_568 $57; $0 unallocated
- Evidence: 11 sources cited across 2 measured variants
- Traps caught: 1
    - scope_569 (Vancouver) is ineligible and was kept out of the rollout
- All checks passed.

### case_479 - pass

- Objective `cost_per_outcome` on `retained_eligible_soundgear_clips_order`, budget $150, cutoff 2026-07-17, secondary `eligible_soundgear_clips_return_rate` <= 10%
- Decision: ad_181@scope_227 $150; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_228 (Florida) is ineligible and was kept out of the rollout
- All checks passed.

### case_480 - pass

- Objective `cost_per_outcome` on `first_confirmed_two_channel_cross_post`, budget $135, cutoff 2026-04-08, secondary `two_channel_publication_failure_rate` <= 12%
- Decision: ad_58@scope_955 $135; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_956: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - ad-limit_380 takes effect after the cutoff and was ignored
- All checks passed.

### case_481 - pass

- Objective `cost_per_outcome` on `first_completed_assigned_test_mode_checkout`, budget $140, cutoff 2026-10-25, secondary `live_mode_misrouting_rate` <= 2%
- Decision: ad_107@scope_572 $140; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_573 (US Pacific) is ineligible and was kept out of the rollout
- All checks passed.

### case_482 - pass

- Objective `cost_per_outcome` on `fulfilled_paid_featured_tiramisu_drink_order`, budget $135, cutoff 2026-07-22, secondary `paid_pickup_cancellation_rate` <= 8%
- Decision: ad_101@scope_574 $67; $68 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 1
    - scope_575 (Orange County) is ineligible and was kept out of the rollout
- All checks passed.

### case_483 - pass

- Objective `cost_per_outcome` on `fulfilled_featured_multipack_order`, budget $145, cutoff 2026-12-20, secondary `stock_related_cancellation_rate` <= 8%
- Decision: ad_67@scope_1312 $145; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1311 (Greater London) is ineligible and was kept out of the rollout
    - scope_1313 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_484 - pass

- Objective `cost_per_outcome` on `eligible_attributed_first_app_open`, budget $140, cutoff 2026-09-18, secondary `install_eligibility_rejection_rate` <= 5%
- Decision: ad_63@scope_957 $140; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_959: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 2
    - scope_958 (designated area A) is ineligible and was kept out of the rollout
    - scope_960 (designated area B) is ineligible and was kept out of the rollout
- All checks passed.

### case_485 - pass

- Objective `cost_per_outcome` on `unique_confirmed_ai_factory_guide_download`, budget $120, cutoff 2026-08-23, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_46@scope_1315 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1314 (Northeast) is ineligible and was kept out of the rollout
    - scope_1316 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_486 - pass

- Objective `cost_per_outcome` on `eligible_attributed_first_app_open`, budget $140, cutoff 2026-09-18, secondary `install_eligibility_rejection_rate` <= 5%
- Decision: ad_165@scope_183 $140; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_184 (designated area B) is ineligible and was kept out of the rollout
- All checks passed.

### case_487 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_kit_request`, budget $120, cutoff 2026-01-27, secondary `kit_eligibility_rejection_rate` <= 12%
- Decision: ad_05@scope_576 $60; $60 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_488 - pass

- Objective `cost_per_outcome` on `attended_eligible_kangoo_e_tech_test_drive`, budget $155, cutoff 2026-04-23, secondary `dealer_no_show_rate` <= 18%
- Decision: ad_75@scope_961 $155; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_962: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - ad-limit_384 takes effect after the cutoff and was ignored
- All checks passed.

### case_490 - pass

- Objective `cost_per_outcome` on `attended_eligible_kangoo_e_tech_test_drive`, budget $204, cutoff 2026-04-22, secondary `dealer_no_show_rate` <= 18%
- Decision: ad_75@scope_317 $85, ad_76@scope_318 $78; $41 unallocated
- Evidence: 13 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_56 takes effect after the cutoff and was ignored
- All checks passed.

### case_491 - pass

- Objective `cost_per_outcome` on `verified_first_sandbox_campaign_published`, budget $120, cutoff 2026-08-28, secondary `first_sandbox_publish_failure_rate` <= 10%
- Decision: ad_132@scope_964 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_963 (Texas) is ineligible and was kept out of the rollout
    - scope_965 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_492 - pass

- Objective `net_value` on `retained_eligible_coastal_collection_order`, budget $155, cutoff 2026-06-18, secondary `coastal_collection_return_rate` <= 8%
- Decision: ad_124@scope_967 $77; $78 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_966: No spendable room in scope_966 for ad_123 (Updated operations approval for stock and contribution by Coastal Collection SKU. Availability is local and cannot be transferred.)
- Traps caught: 1
    - ad-limit_388 takes effect after the cutoff and was ignored
- All checks passed.

### case_494 - pass

- Objective `max_confirmed_outcomes` on `net_fulfilled_featured_apple_unit`, budget $125, cutoff 2026-12-20, secondary `late_gift_fulfillment_rate` <= 6%
- Decision: ad_09@scope_1318 $125; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1319 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_495 - pass

- Objective `cost_per_outcome` on `verified_first_sandbox_campaign_published`, budget $120, cutoff 2026-08-25, secondary `first_sandbox_publish_failure_rate` <= 10%
- Decision: ad_131@scope_1433 $70, ad_132@scope_1434 $50; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - ad-limit_592 takes effect after the cutoff and was ignored
- All checks passed.

### case_497 - pass

- Objective `cost_per_outcome` on `verified_first_published_working_project`, budget $145, cutoff 2026-02-08, secondary `post_publish_verification_failure_rate` <= 10%
- Decision: ad_113@scope_581 $145; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_582 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_498 - pass

- Objective `cost_per_outcome` on `fulfilled_featured_multipack_order`, budget $145, cutoff 2026-12-16, secondary `stock_related_cancellation_rate` <= 8%
- Decision: ad_68@scope_583 $72; $73 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_499 - pass

- Objective `cost_per_outcome` on `retained_eligible_fold8_switcher_order`, budget $160, cutoff 2026-03-25, secondary `eligible_fold8_return_rate` <= 10%
- Decision: ad_41@scope_970 $160; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_971: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - ad-limit_394 takes effect after the cutoff and was ignored
- All checks passed.

### case_500 - pass

- Objective `cost_per_outcome` on `first_verified_assigned_workflow_after_install`, budget $130, cutoff 2026-11-11, secondary `workflow_verification_failure_rate` <= 12%
- Decision: ad_139@scope_1435 $75, ad_140@scope_1436 $55; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - ad-limit_596 takes effect after the cutoff and was ignored
- All checks passed.

### case_501 - pass

- Objective `cost_per_outcome` on `eligible_attributed_first_app_open`, budget $140, cutoff 2026-09-18, secondary `install_eligibility_rejection_rate` <= 5%
- Decision: ad_164@scope_181 $140; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_182 (designated area B) is ineligible and was kept out of the rollout
- All checks passed.

### case_502 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_kit_request`, budget $120, cutoff 2026-01-31, secondary `kit_eligibility_rejection_rate` <= 12%
- Decision: ad_01@scope_1321 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1320 (New York City) is ineligible and was kept out of the rollout
    - scope_1322 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_503 - pass

- Objective `cost_per_outcome` on `first_submitted_review_of_passing_agent_change`, budget $125, cutoff 2026-10-09, secondary `first_exercise_test_failure_rate` <= 12%
- Decision: ad_186@scope_246 $125; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_247 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_505 - pass

- Objective `cost_per_outcome` on `retained_eligible_soundgear_clips_order`, budget $150, cutoff 2026-07-15, secondary `eligible_soundgear_clips_return_rate` <= 10%
- Decision: ad_117@scope_975 $75, ad_118@scope_976 $35; $40 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_507 - pass

- Objective `cost_per_outcome` on `first_completed_eligible_trade_in_estimate`, budget $155, cutoff 2026-11-08, secondary `invalid_estimate_rate` <= 8%
- Decision: ad_37@scope_586 $155; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_587 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_510 - pass

- Objective `cost_per_outcome` on `verified_first_sandbox_campaign_published`, budget $120, cutoff 2026-08-29, secondary `first_sandbox_publish_failure_rate` <= 10%
- Decision: ad_132@scope_590 $120; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_591 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_512 - pass

- Objective `max_confirmed_outcomes` on `net_fulfilled_featured_apple_unit`, budget $125, cutoff 2026-12-17, secondary `late_gift_fulfillment_rate` <= 6%
- Decision: ad_11@scope_980 $62, ad_11@scope_981 $35; $28 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_513 - pass

- Objective `cost_per_outcome` on `fulfilled_paid_featured_tiramisu_drink_order`, budget $135, cutoff 2026-07-24, secondary `paid_pickup_cancellation_rate` <= 8%
- Decision: ad_102@scope_1323 $135; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1324 (Orange County) is ineligible and was kept out of the rollout
    - ad-limit_660 takes effect after the cutoff and was ignored
    - ad-limit_657 takes effect after the cutoff and was ignored
- All checks passed.

### case_514 - pass

- Objective `cost_per_outcome` on `retained_eligible_air_monarch_iv_order`, budget $125, cutoff 2026-09-24, secondary `eligible_air_monarch_iv_return_rate` <= 10%
- Decision: ad_93@scope_983 $62; $63 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_982: No spendable room in scope_982 for ad_92 (Updated operations approval for approved colorway and sizes available to ship. Availability is local and cannot be transferred.)
- Traps caught: 1
    - ad-limit_402 takes effect after the cutoff and was ignored
- All checks passed.

### case_515 - pass

- Objective `cost_per_outcome` on `verified_eligible_in_store_purchase`, budget $150, cutoff 2026-05-19, secondary `invalid_campaign_code_rate` <= 10%
- Decision: ad_72@scope_1437 $85, ad_71@scope_1438 $65; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - ad-limit_600 takes effect after the cutoff and was ignored
- All checks passed.

### case_516 - pass

- Objective `max_confirmed_outcomes` on `net_fulfilled_featured_apple_unit`, budget $125, cutoff 2026-12-18, secondary `late_gift_fulfillment_rate` <= 6%
- Decision: ad_09@scope_1325 $125; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1326 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_517 - pass

- Objective `cost_per_outcome` on `retained_eligible_stack_case_order`, budget $150, cutoff 2026-05-17, secondary `eligible_case_return_rate` <= 10%
- Decision: ad_33@scope_1328 $150; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1327 (Mumbai) is ineligible and was kept out of the rollout
    - scope_1329 (Delhi NCR) is ineligible and was kept out of the rollout
- All checks passed.

### case_518 - pass

- Objective `net_value` on `retained_order_with_featured_creme_bar`, budget $160, cutoff 2026-05-07, secondary `featured_bar_substitution_rate` <= 10%
- Decision: ad_127@scope_594 $160; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 2
    - scope_595 (Toronto) is ineligible and was kept out of the rollout
    - ad-limit_765 takes effect after the cutoff and was ignored
- All checks passed.

### case_519 - pass

- Objective `cost_per_outcome` on `unique_confirmed_intended_guide_download`, budget $140, cutoff 2026-02-21, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_24@scope_984 $140; $0 unallocated
- Evidence: 12 sources cited across 3 measured variants
- Unresolved at the cutoff:
    - scope_985: No spendable room in scope_985 for ad_24
    - scope_986: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - scope_987 (Canada) is ineligible and was kept out of the rollout
- All checks passed.

### case_520 - pass

- Objective `max_confirmed_outcomes` on `first_fulfilled_attributed_app_order`, budget $130, cutoff 2026-06-04, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_12@scope_596 $60, ad_13@scope_596 $70; $0 unallocated
- Evidence: 11 sources cited across 2 measured variants
- Traps caught: 1
    - scope_597 (Vancouver) is ineligible and was kept out of the rollout
- All checks passed.

### case_521 - pass

- Objective `cost_per_outcome` on `attended_eligible_kangoo_e_tech_test_drive`, budget $155, cutoff 2026-04-26, secondary `dealer_no_show_rate` <= 18%
- Decision: ad_75@scope_598 $155; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_599 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_522 - pass

- Objective `cost_per_outcome` on `retained_eligible_air_monarch_iv_order`, budget $125, cutoff 2026-09-23, secondary `eligible_air_monarch_iv_return_rate` <= 10%
- Decision: ad_93@scope_600 $62; $63 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_523 - pass

- Objective `cost_per_outcome` on `first_paid_delivered_eligible_app_order`, budget $120, cutoff 2026-11-17, secondary `first_order_delivery_failure_rate` <= 10%
- Decision: ad_85@scope_1439 $70, ad_86@scope_1440 $50; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - ad-limit_604 takes effect after the cutoff and was ignored
- All checks passed.

### case_525 - pass

- Objective `cost_per_outcome` on `first_completed_assigned_test_mode_checkout`, budget $140, cutoff 2026-10-21, secondary `live_mode_misrouting_rate` <= 2%
- Decision: ad_108@scope_601 $70; $70 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 1
    - scope_602 (US Pacific) is ineligible and was kept out of the rollout
- All checks passed.

### case_526 - pass

- Objective `cost_per_outcome` on `fulfilled_first_app_order_from_new_install`, budget $130, cutoff 2026-10-15, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_97@scope_990 $65, ad_98@scope_991 $35; $30 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_528 - pass

- Objective `cost_per_outcome` on `fulfilled_first_app_order_from_new_install`, budget $130, cutoff 2026-10-17, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_174@scope_211 $130; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_212 (Texas) is ineligible and was kept out of the rollout
- All checks passed.

### case_529 - pass

- Objective `cost_per_outcome` on `retained_eligible_air_monarch_iv_order`, budget $125, cutoff 2026-09-24, secondary `eligible_air_monarch_iv_return_rate` <= 10%
- Decision: ad_93@scope_994 $62, ad_93@scope_995 $35; $28 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_531 - pass

- Objective `cost_per_outcome` on `first_completed_assigned_test_mode_checkout`, budget $140, cutoff 2026-10-24, secondary `live_mode_misrouting_rate` <= 2%
- Decision: ad_177@scope_219 $140; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_220 (US Pacific) is ineligible and was kept out of the rollout
- All checks passed.

### case_532 - pass

- Objective `net_value` on `net_fulfilled_featured_apple_unit`, budget $125, cutoff 2026-12-16, secondary `late_gift_fulfillment_rate` <= 6%
- Decision: ad_11@scope_1441 $125; $0 unallocated
- Evidence: 7 sources cited across 2 measured variants
- All checks passed.

### case_533 - pass

- Objective `cost_per_outcome` on `retained_eligible_fold8_switcher_order`, budget $160, cutoff 2026-03-24, secondary `eligible_fold8_return_rate` <= 10%
- Decision: ad_41@scope_1442 $60, ad_42@scope_1443 $90; $10 unallocated
- Evidence: 14 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_608 takes effect after the cutoff and was ignored
- All checks passed.

### case_534 - pass

- Objective `cost_per_outcome` on `verified_first_sandbox_campaign_published`, budget $120, cutoff 2026-08-29, secondary `first_sandbox_publish_failure_rate` <= 10%
- Decision: ad_131@scope_1331 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1330 (Texas) is ineligible and was kept out of the rollout
    - scope_1332 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_535 - pass

- Objective `cost_per_outcome` on `eligible_attributed_first_app_open`, budget $140, cutoff 2026-09-15, secondary `install_eligibility_rejection_rate` <= 5%
- Decision: ad_63@scope_605 $140; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_536 - pass

- Objective `cost_per_outcome` on `first_completed_assigned_test_mode_checkout`, budget $140, cutoff 2026-10-23, secondary `live_mode_misrouting_rate` <= 2%
- Decision: ad_205@scope_1333 $140; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1334 (US Pacific) is ineligible and was kept out of the rollout
    - ad-limit_846 takes effect after the cutoff and was ignored
    - ad-limit_848 takes effect after the cutoff and was ignored
- All checks passed.

### case_537 - pass

- Objective `cost_per_outcome` on `attended_qualified_token_spend_demo`, budget $130, cutoff 2026-01-14, secondary `qualified_demo_no_show_rate` <= 20%
- Decision: ad_55@scope_996 $65, ad_55@scope_997 $35; $30 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_538 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_gift_claim`, budget $135, cutoff 2026-12-12, secondary `rejected_eligible_area_claim_rate` <= 8%
- Decision: ad_23@scope_999 $135; $0 unallocated
- Evidence: 13 sources cited across 4 measured variants
- Unresolved at the cutoff:
    - scope_998: No spendable room in scope_998 for ad_21 No spendable room in scope_998 for ad_23
- Traps caught: 1
    - scope_1000 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_539 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_kit_request`, budget $120, cutoff 2026-01-30, secondary `kit_eligibility_rejection_rate` <= 12%
- Decision: ad_143@scope_127 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_128 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_541 - pass

- Objective `cost_per_outcome` on `first_verified_assigned_workflow_after_install`, budget $130, cutoff 2026-11-14, secondary `workflow_verification_failure_rate` <= 12%
- Decision: ad_139@scope_250 $130; $0 unallocated
- Evidence: 11 sources cited across 2 measured variants
- Traps caught: 2
    - scope_251 (West Coast) is ineligible and was kept out of the rollout
    - scope_252 (Northeast) is ineligible and was kept out of the rollout
- All checks passed.

### case_542 - pass

- Objective `cost_per_outcome` on `first_completed_assigned_test_mode_checkout`, budget $140, cutoff 2026-10-25, secondary `live_mode_misrouting_rate` <= 2%
- Decision: ad_108@scope_606 $140; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_607 (US Pacific) is ineligible and was kept out of the rollout
- All checks passed.

### case_543 - pass

- Objective `cost_per_outcome` on `first_paid_delivered_eligible_app_order`, budget $120, cutoff 2026-11-20, secondary `first_order_delivery_failure_rate` <= 10%
- Decision: ad_85@scope_1003 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1004 (Hyderabad) is ineligible and was kept out of the rollout
    - scope_1005 (Pune) is ineligible and was kept out of the rollout
- All checks passed.

### case_544 - pass

- Objective `cost_per_outcome` on `retained_eligible_soundgear_clips_order`, budget $150, cutoff 2026-07-15, secondary `eligible_soundgear_clips_return_rate` <= 10%
- Decision: ad_117@scope_1006 $150; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_1007: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - ad-limit_420 takes effect after the cutoff and was ignored
- All checks passed.

### case_545 - pass

- Objective `cost_per_outcome` on `fulfilled_first_app_order_from_new_install`, budget $130, cutoff 2026-10-14, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_98@scope_608 $65; $65 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_546 - pass

- Objective `cost_per_outcome` on `four_distinct_lines_active_and_ports_complete`, budget $145, cutoff 2026-03-12, secondary `number_transfer_failure_rate` <= 10%
- Decision: ad_29@scope_1008 $72, ad_29@scope_1009 $35; $38 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_547 - pass

- Objective `net_value` on `retained_eligible_coastal_collection_order`, budget $155, cutoff 2026-06-20, secondary `coastal_collection_return_rate` <= 8%
- Decision: ad_124@scope_1011 $155; $0 unallocated
- Evidence: 13 sources cited across 4 measured variants
- Unresolved at the cutoff:
    - scope_1010: No spendable room in scope_1010 for ad_123 No spendable room in scope_1010 for ad_124
- Traps caught: 1
    - scope_1012 (Massachusetts) is ineligible and was kept out of the rollout
- All checks passed.

### case_548 - pass

- Objective `cost_per_outcome` on `verified_first_published_working_project`, budget $145, cutoff 2026-02-06, secondary `post_publish_verification_failure_rate` <= 10%
- Decision: ad_113@scope_609 $145; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_610 (Singapore) is ineligible and was kept out of the rollout
- All checks passed.

### case_550 - pass

- Objective `max_confirmed_outcomes` on `net_fulfilled_featured_apple_unit`, budget $125, cutoff 2026-12-19, secondary `late_gift_fulfillment_rate` <= 6%
- Decision: ad_145@scope_131 $125; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_132 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_551 - pass

- Objective `cost_per_outcome` on `first_submitted_review_of_passing_agent_change`, budget $125, cutoff 2026-10-10, secondary `first_exercise_test_failure_rate` <= 12%
- Decision: ad_136@scope_613 $125; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_614 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_552 - pass

- Objective `cost_per_outcome` on `eligible_attributed_first_app_open`, budget $140, cutoff 2026-09-16, secondary `install_eligibility_rejection_rate` <= 5%
- Decision: ad_63@scope_1013 $70, ad_64@scope_1014 $35; $35 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_553 - pass

- Objective `cost_per_outcome` on `first_verified_assigned_workflow_after_install`, budget $130, cutoff 2026-11-15, secondary `workflow_verification_failure_rate` <= 12%
- Decision: ad_139@scope_615 $130; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_616 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_554 - pass

- Objective `cost_per_outcome` on `verified_first_published_working_project`, budget $145, cutoff 2026-02-06, secondary `post_publish_verification_failure_rate` <= 10%
- Decision: ad_114@scope_617 $145; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_618 (Singapore) is ineligible and was kept out of the rollout
- All checks passed.

### case_555 - pass

- Objective `cost_per_outcome` on `eligible_attributed_first_app_open`, budget $140, cutoff 2026-09-15, secondary `install_eligibility_rejection_rate` <= 5%
- Decision: ad_64@scope_619 $70; $70 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_556 - pass

- Objective `cost_per_outcome` on `four_distinct_lines_active_and_ports_complete`, budget $145, cutoff 2026-03-12, secondary `number_transfer_failure_rate` <= 10%
- Decision: ad_28@scope_1015 $72, ad_29@scope_1016 $35; $38 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_557 - pass

- Objective `net_value` on `retained_eligible_playset_order`, budget $125, cutoff 2026-12-17, secondary `late_gift_delivery_rate` <= 8%
- Decision: ad_51@scope_1018 $62; $63 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_1017: No spendable room in scope_1017 for ad_50 (Updated operations approval for playset SKU stock before the gift-delivery promise. Availability is local and cannot be transferred.)
- Traps caught: 1
    - ad-limit_430 takes effect after the cutoff and was ignored
- All checks passed.

### case_559 - pass

- Objective `net_value` on `retained_eligible_playset_order`, budget $125, cutoff 2026-12-16, secondary `late_gift_delivery_rate` <= 8%
- Decision: ad_51@scope_622 $62; $63 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_561 - pass

- Objective `cost_per_outcome` on `fulfilled_featured_multipack_order`, budget $145, cutoff 2026-12-19, secondary `stock_related_cancellation_rate` <= 8%
- Decision: ad_67@scope_187 $145; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_188 (West Midlands) is ineligible and was kept out of the rollout
    - ad_166@scope_187 secondary result was pending at the cutoff and was not treated as zero
- All checks passed.

### case_562 - pass

- Objective `cost_per_outcome` on `attended_qualified_token_spend_demo`, budget $130, cutoff 2026-01-17, secondary `qualified_demo_no_show_rate` <= 20%
- Decision: ad_54@scope_623 $130; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_624 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_565 - pass

- Objective `cost_per_outcome` on `verified_first_sandbox_campaign_published`, budget $120, cutoff 2026-08-28, secondary `first_sandbox_publish_failure_rate` <= 10%
- Decision: ad_184@scope_239 $120; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - scope_240 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_567 - pass

- Objective `cost_per_outcome` on `first_completed_eligible_trade_in_estimate`, budget $155, cutoff 2026-11-05, secondary `invalid_estimate_rate` <= 8%
- Decision: ad_37@scope_1025 $155; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_1026: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - ad-limit_444 takes effect after the cutoff and was ignored
- All checks passed.

### case_568 - pass

- Objective `max_confirmed_outcomes` on `net_fulfilled_featured_apple_unit`, budget $125, cutoff 2026-12-16, secondary `late_gift_fulfillment_rate` <= 6%
- Decision: ad_09@scope_627 $125; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_569 - pass

- Objective `net_value` on `retained_eligible_playset_order`, budget $125, cutoff 2026-12-16, secondary `late_gift_delivery_rate` <= 8%
- Decision: ad_51@scope_1444 $125; $0 unallocated
- Evidence: 7 sources cited across 2 measured variants
- All checks passed.

### case_570 - pass

- Objective `cost_per_outcome` on `first_fulfilled_attributed_app_order`, budget $130, cutoff 2026-06-04, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_12@scope_1335 $130; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1336 (Boston) is ineligible and was kept out of the rollout
    - ad-limit_636 takes effect after the cutoff and was ignored
    - ad-limit_633 takes effect after the cutoff and was ignored
- All checks passed.

### case_571 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_gift_claim`, budget $135, cutoff 2026-12-09, secondary `rejected_eligible_area_claim_rate` <= 8%
- Decision: ad_23@scope_628 $67; $68 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 1
    - scope_629 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_572 - pass

- Objective `cost_per_outcome` on `verified_first_sandbox_campaign_published`, budget $120, cutoff 2026-08-27, secondary `first_sandbox_publish_failure_rate` <= 10%
- Decision: ad_131@scope_1337 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1338 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_573 - pass

- Objective `cost_per_outcome` on `verified_first_published_working_project`, budget $145, cutoff 2026-02-08, secondary `post_publish_verification_failure_rate` <= 10%
- Decision: ad_113@scope_1340 $145; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1339 (Northeast) is ineligible and was kept out of the rollout
    - scope_1341 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_574 - pass

- Objective `cost_per_outcome` on `retained_eligible_stack_case_order`, budget $150, cutoff 2026-05-14, secondary `eligible_case_return_rate` <= 10%
- Decision: ad_33@scope_1027 $150; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_1028: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - ad-limit_448 takes effect after the cutoff and was ignored
- All checks passed.

### case_575 - pass

- Objective `cost_per_outcome` on `retained_eligible_stack_case_order`, budget $150, cutoff 2026-05-14, secondary `eligible_case_return_rate` <= 10%
- Decision: ad_34@scope_1029 $75, ad_34@scope_1030 $35; $40 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_576 - pass

- Objective `cost_per_outcome` on `first_confirmed_two_channel_cross_post`, budget $135, cutoff 2026-04-08, secondary `two_channel_publication_failure_rate` <= 12%
- Decision: ad_61@scope_1032 $67; $68 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_1031: No spendable room in scope_1031 for ad_58 (Updated operations approval for workspaces that can connect both assigned test channels. Availability is local and cannot be transferred.)
- Traps caught: 1
    - ad-limit_454 takes effect after the cutoff and was ignored
- All checks passed.

### case_577 - pass

- Objective `net_value` on `retained_eligible_playset_order`, budget $125, cutoff 2026-12-20, secondary `late_gift_delivery_rate` <= 8%
- Decision: ad_51@scope_630 $125; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_631 (Midwest) is ineligible and was kept out of the rollout
- All checks passed.

### case_578 - pass

- Objective `cost_per_outcome` on `first_completed_assigned_test_mode_checkout`, budget $140, cutoff 2026-10-21, secondary `live_mode_misrouting_rate` <= 2%
- Decision: ad_108@scope_632 $70; $70 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 1
    - scope_633 (US Pacific) is ineligible and was kept out of the rollout
- All checks passed.

### case_579 - pass

- Objective `cost_per_outcome` on `unique_confirmed_intended_guide_download`, budget $140, cutoff 2026-02-20, secondary `failed_guide_delivery_rate` <= 8%
- Decision: ad_210@scope_1342 $140; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1343 (Canada) is ineligible and was kept out of the rollout
    - ad-limit_882 takes effect after the cutoff and was ignored
    - ad-limit_884 takes effect after the cutoff and was ignored
- All checks passed.

### case_580 - pass

- Objective `cost_per_outcome` on `fulfilled_eligible_first_grocery_order`, budget $160, cutoff 2026-07-05, secondary `substitution_rate` <= 10%
- Decision: ad_82@scope_634 $160; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_635 (Chicago) is ineligible and was kept out of the rollout
- All checks passed.

### case_581 - pass

- Objective `cost_per_outcome` on `fulfilled_featured_multipack_order`, budget $145, cutoff 2026-12-18, secondary `stock_related_cancellation_rate` <= 8%
- Decision: ad_67@scope_1344 $145; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1345 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_582 - pass

- Objective `cost_per_outcome` on `verified_eligible_in_store_purchase`, budget $150, cutoff 2026-05-23, secondary `invalid_campaign_code_rate` <= 10%
- Decision: ad_72@scope_1347 $150; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_1348: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 2
    - scope_1346 (Parbhani) is ineligible and was kept out of the rollout
    - scope_1349 (Nashik) is ineligible and was kept out of the rollout
- All checks passed.

### case_584 - pass

- Objective `cost_per_outcome` on `retained_eligible_fold8_switcher_order`, budget $160, cutoff 2026-03-25, secondary `eligible_fold8_return_rate` <= 10%
- Decision: ad_42@scope_1033 $80, ad_42@scope_1034 $35; $45 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_585 - pass

- Objective `cost_per_outcome` on `retained_eligible_soundgear_clips_order`, budget $150, cutoff 2026-07-15, secondary `eligible_soundgear_clips_return_rate` <= 10%
- Decision: ad_118@scope_1035 $75, ad_118@scope_1036 $35; $40 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_586 - pass

- Objective `max_confirmed_outcomes` on `attended_eligible_kangoo_e_tech_test_drive`, budget $155, cutoff 2026-04-24, secondary `dealer_no_show_rate` <= 18%
- Decision: ad_75@scope_638 $82, ad_76@scope_638 $73; $0 unallocated
- Evidence: 11 sources cited across 2 measured variants
- Traps caught: 1
    - scope_639 (Lyon) is ineligible and was kept out of the rollout
- All checks passed.

### case_587 - pass

- Objective `cost_per_outcome` on `first_confirmed_two_channel_cross_post`, budget $135, cutoff 2026-04-11, secondary `two_channel_publication_failure_rate` <= 12%
- Decision: ad_58@scope_1351 $135; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1350 (US Eastern) is ineligible and was kept out of the rollout
    - scope_1352 (US Pacific) is ineligible and was kept out of the rollout
- All checks passed.

### case_588 - pass

- Objective `cost_per_outcome` on `retained_eligible_air_monarch_iv_order`, budget $125, cutoff 2026-09-25, secondary `eligible_air_monarch_iv_return_rate` <= 10%
- Decision: ad_219@scope_1353 $125; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1354 (New York) is ineligible and was kept out of the rollout
    - ad-limit_930 takes effect after the cutoff and was ignored
    - ad-limit_932 takes effect after the cutoff and was ignored
- All checks passed.

### case_589 - pass

- Objective `net_value` on `retained_eligible_playset_order`, budget $125, cutoff 2026-12-17, secondary `late_gift_delivery_rate` <= 8%
- Decision: ad_50@scope_1037 $125; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_1038: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - ad-limit_462 takes effect after the cutoff and was ignored
- All checks passed.

### case_590 - pass

- Objective `cost_per_outcome` on `verified_first_sandbox_campaign_published`, budget $120, cutoff 2026-08-29, secondary `first_sandbox_publish_failure_rate` <= 10%
- Decision: ad_131@scope_640 $120; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_641 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_591 - pass

- Objective `net_value` on `retained_eligible_coastal_collection_order`, budget $155, cutoff 2026-06-18, secondary `coastal_collection_return_rate` <= 8%
- Decision: ad_124@scope_1039 $77, ad_124@scope_1040 $35; $43 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_592 - pass

- Objective `cost_per_outcome` on `attended_eligible_kangoo_e_tech_test_drive`, budget $204, cutoff 2026-04-22, secondary `dealer_no_show_rate` <= 18%
- Decision: ad_75@scope_315 $69, ad_76@scope_316 $78; $57 unallocated
- Evidence: 13 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_53 takes effect after the cutoff and was ignored
- All checks passed.

### case_593 - pass

- Objective `cost_per_outcome` on `first_verified_assigned_workflow_after_install`, budget $130, cutoff 2026-11-14, secondary `workflow_verification_failure_rate` <= 12%
- Decision: ad_139@scope_1041 $130; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1042 (Northeast) is ineligible and was kept out of the rollout
    - scope_1043 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_595 - pass

- Objective `cost_per_outcome` on `verified_eligible_in_store_purchase`, budget $150, cutoff 2026-05-21, secondary `invalid_campaign_code_rate` <= 10%
- Decision: ad_71@scope_1355 $150; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_1356: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - scope_1357 (Nashik) is ineligible and was kept out of the rollout
- All checks passed.

### case_596 - pass

- Objective `cost_per_outcome` on `retained_eligible_fold8_switcher_order`, budget $160, cutoff 2026-03-27, secondary `eligible_fold8_return_rate` <= 10%
- Decision: ad_41@scope_162 $160; $0 unallocated
- Evidence: 11 sources cited across 2 measured variants
- Traps caught: 2
    - scope_163 (Texas) is ineligible and was kept out of the rollout
    - scope_164 (California) is ineligible and was kept out of the rollout
- All checks passed.

### case_597 - pass

- Objective `max_confirmed_outcomes` on `net_fulfilled_featured_apple_unit`, budget $125, cutoff 2026-12-16, secondary `late_gift_fulfillment_rate` <= 6%
- Decision: ad_11@scope_642 $62; $63 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_598 - pass

- Objective `cost_per_outcome` on `retained_eligible_stack_case_order`, budget $207, cutoff 2026-05-13, secondary `eligible_case_return_rate` <= 10%
- Decision: ad_33@scope_303 $60, ad_34@scope_304 $82; $65 unallocated
- Evidence: 13 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_35 takes effect after the cutoff and was ignored
- All checks passed.

### case_599 - pass

- Objective `cost_per_outcome` on `first_confirmed_two_channel_cross_post`, budget $135, cutoff 2026-04-09, secondary `two_channel_publication_failure_rate` <= 12%
- Decision: ad_58@scope_1358 $135; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1359 (US Pacific) is ineligible and was kept out of the rollout
- All checks passed.

### case_600 - pass

- Objective `cost_per_outcome` on `eligible_attributed_first_app_open`, budget $140, cutoff 2026-09-15, secondary `install_eligibility_rejection_rate` <= 5%
- Decision: ad_63@scope_1445 $50, ad_64@scope_1446 $80; $10 unallocated
- Evidence: 14 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_612 takes effect after the cutoff and was ignored
- All checks passed.

### case_601 - pass

- Objective `cost_per_outcome` on `first_fulfilled_attributed_app_order`, budget $130, cutoff 2026-06-06, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_13@scope_1361 $130; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1362 (Boston) is ineligible and was kept out of the rollout
- All checks passed.

### case_602 - pass

- Objective `cost_per_outcome` on `verified_first_sandbox_campaign_published`, budget $120, cutoff 2026-08-28, secondary `first_sandbox_publish_failure_rate` <= 10%
- Decision: ad_131@scope_1047 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1048 (Texas) is ineligible and was kept out of the rollout
    - scope_1049 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_603 - pass

- Objective `cost_per_outcome` on `fulfilled_featured_multipack_order`, budget $145, cutoff 2026-12-19, secondary `stock_related_cancellation_rate` <= 8%
- Decision: ad_67@scope_1050 $145; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1051 (Greater London) is ineligible and was kept out of the rollout
    - scope_1052 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_604 - pass

- Objective `cost_per_outcome` on `verified_eligible_in_store_purchase`, budget $150, cutoff 2026-05-21, secondary `invalid_campaign_code_rate` <= 10%
- Decision: ad_71@scope_644 $150; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_643: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - scope_645 (nonparticipating parlour catchment) is ineligible and was kept out of the rollout
- All checks passed.

### case_605 - pass

- Objective `cost_per_outcome` on `fulfilled_featured_multipack_order`, budget $145, cutoff 2026-12-17, secondary `stock_related_cancellation_rate` <= 8%
- Decision: ad_68@scope_1053 $72, ad_68@scope_1054 $35; $38 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_606 - pass

- Objective `net_value` on `retained_eligible_playset_order`, budget $125, cutoff 2026-12-20, secondary `late_gift_delivery_rate` <= 8%
- Decision: ad_50@scope_1364 $125; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1363 (Northeast) is ineligible and was kept out of the rollout
    - scope_1365 (Midwest) is ineligible and was kept out of the rollout
- All checks passed.

### case_607 - pass

- Objective `cost_per_outcome` on `first_completed_eligible_trade_in_estimate`, budget $155, cutoff 2026-11-08, secondary `invalid_estimate_rate` <= 8%
- Decision: ad_37@scope_1367 $155; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1366 (California) is ineligible and was kept out of the rollout
    - scope_1368 (New York) is ineligible and was kept out of the rollout
- All checks passed.

### case_608 - pass

- Objective `cost_per_outcome` on `four_distinct_lines_active_and_ports_complete`, budget $145, cutoff 2026-03-14, secondary `number_transfer_failure_rate` <= 10%
- Decision: ad_29@scope_1056 $145; $0 unallocated
- Evidence: 13 sources cited across 4 measured variants
- Unresolved at the cutoff:
    - scope_1055: No spendable room in scope_1055 for ad_28 No spendable room in scope_1055 for ad_29
- Traps caught: 1
    - scope_1057 (Houston) is ineligible and was kept out of the rollout
- All checks passed.

### case_609 - pass

- Objective `cost_per_outcome` on `first_verified_assigned_workflow_after_install`, budget $130, cutoff 2026-11-11, secondary `workflow_verification_failure_rate` <= 12%
- Decision: ad_140@scope_646 $65; $65 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_610 - pass

- Objective `net_value` on `retained_eligible_coastal_collection_order`, budget $155, cutoff 2026-06-19, secondary `coastal_collection_return_rate` <= 8%
- Decision: ad_123@scope_1369 $155; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1370 (Massachusetts) is ineligible and was kept out of the rollout
- All checks passed.

### case_611 - pass

- Objective `cost_per_outcome` on `first_submitted_review_of_passing_agent_change`, budget $125, cutoff 2026-10-09, secondary `first_exercise_test_failure_rate` <= 12%
- Decision: ad_135@scope_1058 $125; $0 unallocated
- Evidence: 13 sources cited across 4 measured variants
- Unresolved at the cutoff:
    - scope_1059: No spendable room in scope_1059 for ad_135 No spendable room in scope_1059 for ad_136
- Traps caught: 1
    - scope_1060 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_612 - pass

- Objective `cost_per_outcome` on `four_distinct_lines_active_and_ports_complete`, budget $145, cutoff 2026-03-13, secondary `number_transfer_failure_rate` <= 10%
- Decision: ad_197@scope_1371 $145; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1372 (Houston) is ineligible and was kept out of the rollout
    - ad-limit_798 takes effect after the cutoff and was ignored
    - ad-limit_800 takes effect after the cutoff and was ignored
- All checks passed.

### case_613 - pass

- Objective `cost_per_outcome` on `verified_first_published_working_project`, budget $145, cutoff 2026-02-07, secondary `post_publish_verification_failure_rate` <= 10%
- Decision: ad_180@scope_225 $145; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_226 (West Coast) is ineligible and was kept out of the rollout
- All checks passed.

### case_614 - pass

- Objective `cost_per_outcome` on `confirmed_eligible_gift_claim`, budget $135, cutoff 2026-12-11, secondary `rejected_eligible_area_claim_rate` <= 8%
- Decision: ad_21@scope_1373 $116, ad_23@scope_1373 $19; $0 unallocated
- Evidence: 11 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1374 (West Midlands) is ineligible and was kept out of the rollout
    - ad-limit_681 takes effect after the cutoff and was ignored
    - ad-limit_684 takes effect after the cutoff and was ignored
- All checks passed.

### case_617 - pass

- Objective `cost_per_outcome` on `retained_eligible_air_monarch_iv_order`, budget $125, cutoff 2026-09-24, secondary `eligible_air_monarch_iv_return_rate` <= 10%
- Decision: ad_92@scope_1066 $125; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_1067: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - ad-limit_471 takes effect after the cutoff and was ignored
- All checks passed.

### case_618 - pass

- Objective `cost_per_outcome` on `retained_eligible_fold8_switcher_order`, budget $160, cutoff 2026-03-24, secondary `eligible_fold8_return_rate` <= 10%
- Decision: ad_41@scope_1447 $95, ad_42@scope_1448 $65; $0 unallocated
- Evidence: 14 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_616 takes effect after the cutoff and was ignored
- All checks passed.

### case_619 - pass

- Objective `cost_per_outcome` on `fulfilled_eligible_first_grocery_order`, budget $160, cutoff 2026-07-01, secondary `substitution_rate` <= 10%
- Decision: ad_82@scope_647 $80; $80 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_620 - pass

- Objective `cost_per_outcome` on `eligible_attributed_first_app_open`, budget $140, cutoff 2026-09-16, secondary `install_eligibility_rejection_rate` <= 5%
- Decision: ad_64@scope_1068 $70, ad_64@scope_1069 $35; $35 unallocated
- Evidence: 13 sources cited across 3 measured variants
- All checks passed.

### case_621 - pass

- Objective `cost_per_outcome` on `first_paid_delivered_eligible_app_order`, budget $120, cutoff 2026-11-17, secondary `first_order_delivery_failure_rate` <= 10%
- Decision: ad_85@scope_648 $120; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_622 - pass

- Objective `cost_per_outcome` on `fulfilled_first_app_order_from_new_install`, budget $130, cutoff 2026-10-15, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_97@scope_1070 $130; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_1071: The budget was taken by placements that rank better on the client's objective.
- Traps caught: 1
    - ad-limit_477 takes effect after the cutoff and was ignored
- All checks passed.

### case_624 - pass

- Objective `cost_per_outcome` on `retained_eligible_soundgear_clips_order`, budget $150, cutoff 2026-07-17, secondary `eligible_soundgear_clips_return_rate` <= 10%
- Decision: ad_117@scope_1074 $150; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1075 (California) is ineligible and was kept out of the rollout
    - scope_1076 (Florida) is ineligible and was kept out of the rollout
- All checks passed.

### case_625 - pass

- Objective `cost_per_outcome` on `attended_eligible_kangoo_e_tech_test_drive`, budget $155, cutoff 2026-04-24, secondary `dealer_no_show_rate` <= 18%
- Decision: ad_75@scope_1375 $155; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1376 (West Midlands) is ineligible and was kept out of the rollout
    - ad-limit_696 takes effect after the cutoff and was ignored
    - ad-limit_693 takes effect after the cutoff and was ignored
- All checks passed.

### case_626 - pass

- Objective `net_value` on `fulfilled_eligible_first_grocery_order`, budget $160, cutoff 2026-07-03, secondary `substitution_rate` <= 10%
- Decision: ad_81@scope_649 $160; $0 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Traps caught: 2
    - scope_650 (Monterrey) is ineligible and was kept out of the rollout
    - ad-limit_759 takes effect after the cutoff and was ignored
- All checks passed.

### case_627 - pass

- Objective `cost_per_outcome` on `first_verified_assigned_workflow_after_install`, budget $130, cutoff 2026-11-13, secondary `workflow_verification_failure_rate` <= 12%
- Decision: ad_203@scope_1377 $130; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 3
    - scope_1378 (West Coast) is ineligible and was kept out of the rollout
    - ad-limit_834 takes effect after the cutoff and was ignored
    - ad-limit_836 takes effect after the cutoff and was ignored
- All checks passed.

### case_628 - pass

- Objective `cost_per_outcome` on `fulfilled_eligible_first_grocery_order`, budget $160, cutoff 2026-07-01, secondary `substitution_rate` <= 10%
- Decision: ad_81@scope_1449 $60, ad_82@scope_1450 $90; $10 unallocated
- Evidence: 14 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_620 takes effect after the cutoff and was ignored
- All checks passed.

### case_629 - pass

- Objective `cost_per_outcome` on `attended_eligible_kangoo_e_tech_test_drive`, budget $155, cutoff 2026-04-23, secondary `dealer_no_show_rate` <= 18%
- Decision: ad_76@scope_1078 $77; $78 unallocated
- Evidence: 10 sources cited across 2 measured variants
- Unresolved at the cutoff:
    - scope_1077: No spendable room in scope_1077 for ad_75 (Updated operations approval for eligible dealer appointments by trim and market. Availability is local and cannot be transferred.)
- Traps caught: 1
    - ad-limit_485 takes effect after the cutoff and was ignored
- All checks passed.

### case_631 - pass

- Objective `cost_per_outcome` on `fulfilled_first_app_order_from_new_install`, budget $130, cutoff 2026-10-14, secondary `seven_day_uninstall_rate` <= 10%
- Decision: ad_97@scope_1451 $80, ad_98@scope_1452 $50; $0 unallocated
- Evidence: 14 sources cited across 3 measured variants
- Traps caught: 1
    - ad-limit_624 takes effect after the cutoff and was ignored
- All checks passed.

### case_632 - pass

- Objective `cost_per_outcome` on `attended_eligible_kangoo_e_tech_test_drive`, budget $155, cutoff 2026-04-25, secondary `dealer_no_show_rate` <= 18%
- Decision: ad_168@scope_194 $155; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_195 (West Midlands) is ineligible and was kept out of the rollout
- All checks passed.

### case_634 - pass

- Objective `cost_per_outcome` on `first_completed_eligible_trade_in_estimate`, budget $155, cutoff 2026-11-04, secondary `invalid_estimate_rate` <= 8%
- Decision: ad_37@scope_653 $155; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_635 - pass

- Objective `cost_per_outcome` on `first_verified_assigned_workflow_after_install`, budget $130, cutoff 2026-11-11, secondary `workflow_verification_failure_rate` <= 12%
- Decision: ad_139@scope_654 $130; $0 unallocated
- Evidence: 8 sources cited across 2 measured variants
- All checks passed.

### case_638 - pass

- Objective `cost_per_outcome` on `verified_eligible_in_store_purchase`, budget $150, cutoff 2026-05-22, secondary `invalid_campaign_code_rate` <= 10%
- Decision: ad_188@scope_1453 $150; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1454 (Parbhani) is ineligible and was kept out of the rollout
- All checks passed.

### case_639 - pass

- Objective `cost_per_outcome` on `verified_eligible_in_store_purchase`, budget $150, cutoff 2026-05-22, secondary `invalid_campaign_code_rate` <= 10%
- Decision: ad_188@scope_1455 $150; $0 unallocated
- Evidence: 12 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1456 (Parbhani) is ineligible and was kept out of the rollout
- All checks passed.

### case_640 - pass

- Objective `cost_per_outcome` on `first_paid_delivered_eligible_app_order`, budget $120, cutoff 2026-11-20, secondary `first_order_delivery_failure_rate` <= 10%
- Decision: ad_189@scope_1458 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1459 (Pune) is ineligible and was kept out of the rollout
- All checks passed.

### case_641 - pass

- Objective `cost_per_outcome` on `first_paid_delivered_eligible_app_order`, budget $120, cutoff 2026-11-20, secondary `first_order_delivery_failure_rate` <= 10%
- Decision: ad_190@scope_1460 $120; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 1
    - scope_1461 (Pune) is ineligible and was kept out of the rollout
- All checks passed.

### case_642 - pass

- Objective `cost_per_outcome` on `first_completed_assigned_test_mode_checkout`, budget $140, cutoff 2026-10-24, secondary `live_mode_misrouting_rate` <= 2%
- Decision: ad_107@scope_1462 $140; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1463 (US Pacific) is ineligible and was kept out of the rollout
    - ad_191@scope_1462 secondary result was pending at the cutoff and was not treated as zero
- All checks passed.

### case_643 - pass

- Objective `cost_per_outcome` on `first_completed_assigned_test_mode_checkout`, budget $140, cutoff 2026-10-24, secondary `live_mode_misrouting_rate` <= 2%
- Decision: ad_107@scope_1464 $140; $0 unallocated
- Evidence: 9 sources cited across 2 measured variants
- Traps caught: 2
    - scope_1465 (US Pacific) is ineligible and was kept out of the rollout
    - ad_191@scope_1464 secondary result was pending at the cutoff and was not treated as zero
- All checks passed.

