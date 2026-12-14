from benchmarks.scripts import scout129_resumed as run


def test_resumed_roles_have_hard_ceilings_and_no_fallback():
    assert run.ROUTE["only"] == ["deepseek"]
    assert not run.ROUTE["allow_fallbacks"]
    assert run.ROUTE["require_parameters"]
    assert run.ROUTE["max_price"] == {"prompt": 0.3, "completion": 1.2}
    assert sum(run.CAPS.values()) == 8_000_000_000
    assert run.ROUTER_RESERVE >= (1048576 * 300 + 32768 * 1200) * 1.08
    matrix = run.load(run.E / "matrix.json")
    first = run.load(run.E.parent / "105-ds1214-upstream/matrix.json")
    for lane, planned in matrix["reservation_planned_nanousd"].items():
        assert planned <= run.CAPS[lane]
    for slot, row in matrix["cases"].items():
        assert row["digest"] == first["cases"][slot]["digest"]


def test_closure_separates_inference_and_credit_provision():
    costs = []
    provisions = []
    for lane, cap in run.CAPS.items():
        wallet = run.load(run.E / f"wallet-{lane}.json")
        assert wallet["closed"] and wallet["unknown_reserved_nanousd"] == 0
        assert wallet["accounted_known_nanousd"] <= cap
        for call in wallet["calls"]:
            assert 0 <= call["cost_nanousd"] <= call["reservation"]
            direct = round(call["provider_cost_usd"] * 1e9) if call["model"] == run.MODEL else call["cost_nanousd"]
            costs.append(direct)
            provisions.append(call["cost_nanousd"] - direct)
    assert len(costs) == 7
    assert sum(costs) == 116_898_550
    assert sum(provisions) == 1_032_144
