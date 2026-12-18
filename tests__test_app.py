def test_portion_scaling_math():
    per100 = {'calories': 90, 'protein': 2, 'carbs': 20, 'fat': 1, 'fiber': 3}
    grams = 150
    assert per100['calories'] * grams / 100 == 135
    assert per100['protein'] * grams / 100 == 3


def test_json_output_parser():
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location('nutrition_app', Path(__file__).parents[1] / 'app.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    parsed = mod.parse_json_output('{"foods": [{"name": "apple"}]}')
    assert parsed['foods'][0]['name'] == 'apple'
