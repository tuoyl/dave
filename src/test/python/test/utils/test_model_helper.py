import utils.model_helper as ModelHelper


def test_model_helper_stingray_modeling_calls_stay_behind_adapter():
    with open(ModelHelper.__file__) as model_helper_file:
        source = model_helper_file.read()

    assert "from stingray.modeling import" not in source
    assert "PSDLogLikelihood" not in source
    assert "ParameterEstimation" not in source
    assert "fit_psd_log_likelihood" in source


def test_get_astropy_model_from_dave_models_combines_models_and_starting_params():
    model, starting_params = ModelHelper.get_astropy_model_from_dave_models([
        {
            "type": "Const",
            "amplitude": 2.0,
        },
        {
            "type": "Gaussian",
            "amplitude": 4.0,
            "mean": 1.5,
            "stddev": 0.2,
            "fixed": ["mean"],
        },
    ])

    assert model is not None
    assert starting_params == [2.0, 4.0, 0.2]
