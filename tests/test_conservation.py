from __future__ import annotations


def test_production_input_consumption_matches_facility_outputs(run_short_simulation):
    result = run_short_simulation()

    for epoch_snapshot in result.history:
        accounting = epoch_snapshot["accounting"]
        facility_outputs = accounting["facility_outputs"]
        recipes = epoch_snapshot["recipes"]
        expected_consumption: dict[str, float] = {}
        expected_output_totals: dict[str, float] = {}

        for outputs in facility_outputs.values():
            recipe_id = outputs["recipe_id"]
            batches = outputs["batches"]
            recipe = recipes[recipe_id]
            expected_output_totals[recipe["output_item_id"]] = (
                expected_output_totals.get(recipe["output_item_id"], 0.0)
                + (recipe["output_quantity"] * batches)
            )
            for recipe_input in recipe["inputs"]:
                expected_consumption[recipe_input["item_id"]] = (
                    expected_consumption.get(recipe_input["item_id"], 0.0)
                    + (recipe_input["quantity"] * batches)
                )

        actual_consumption = accounting["production_inputs_consumed"]
        for item_id, expected_qty in expected_consumption.items():
            actual_qty = actual_consumption.get(item_id, 0.0)
            assert actual_qty == expected_qty

        produced = accounting["item_produced"]
        for item_id, expected_output in expected_output_totals.items():
            assert produced.get(item_id, 0.0) == expected_output
