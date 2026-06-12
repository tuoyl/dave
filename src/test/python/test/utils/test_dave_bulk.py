import os

import utils.dave_bulk as DaveBulk


def test_bulk_hendrics_calls_stay_behind_stingray_compat():
    with open(DaveBulk.__file__) as bulk_file:
        source = bulk_file.read()

    assert "from hendrics.lcurve import" not in source
    assert "from hendrics.fspec import" not in source
    assert "from hendrics.io import HEN_FILE_EXTENSION" not in source
    assert "run_lightcurve_bulk_analysis" in source
    assert "run_frequency_spectrum_bulk_analysis" in source
    assert "get_intermediate_file_extension" in source


def test_bulk_lightcurve_analysis_invokes_adapter_with_expected_args(tmp_path, monkeypatch):
    received_args = []

    def fake_run_lightcurve_bulk_analysis(args):
        received_args.append(args)
        output_dir = args[args.index("--outdir") + 1]
        os.makedirs(output_dir)
        with open(os.path.join(output_dir, "result.p"), "w") as result_file:
            result_file.write("result")

    monkeypatch.setattr(
        DaveBulk,
        "run_lightcurve_bulk_analysis",
        fake_run_lightcurve_bulk_analysis,
    )

    result = DaveBulk.bulk_analisys(
        filenames=["input.p"],
        plot_configs=[
            {
                "id": "bulk_lc",
                "class": "LcPlot",
                "dt": 16,
                "filters": [],
            }
        ],
        outdir=str(tmp_path),
    )

    assert received_args == [
        ["--outdir", str(tmp_path / "bulk_lc"), "--bintime", "16", "input.p"]
    ]
    assert result == {
        "outdir": str(tmp_path),
        "plot_configs": [
            {
                "plotId": "bulk_lc",
                "filenames": ["result.p"],
            }
        ],
    }
