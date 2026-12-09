
import pytest

from biotrack_mcp.analysis import calculate_dilution


@pytest.mark.parametrize(
    "stock, target, volume, expected_stock, expected_diluent",
    [
        (100, 20, 50, 10, 40),
        (200, 50, 100, 25, 75),
        (100, 100, 50, 50, 0),
        (100, 0, 50, 0, 50),
    ]
)
def test_valid_dilution(
    stock,
    target,
    volume,
    expected_stock,
    expected_diluent
):
    result = calculate_dilution(stock, target, volume)

    assert result["stock_volume_ml"] == pytest.approx(
        expected_stock
    )

    assert result["diluent_volume_ml"] == pytest.approx(
        expected_diluent
    )

    assert (
        result["stock_volume_ml"]
        + result["diluent_volume_ml"]
    ) == pytest.approx(volume)


@pytest.mark.parametrize(
    "stock, target, volume",
    [
        (0, 20, 50),
        (-100, 20, 50),
        (100, -20, 50),
        (100, 200, 50),
        (100, 20, 0),
        (100, 20, -50),
        (float("nan"), 20, 50),
        (100, 20, float("inf")),
    ]
)
def test_invalid_dilution(stock, target, volume):

    with pytest.raises(ValueError):
        calculate_dilution(stock, target, volume)
