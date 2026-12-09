
import math


def calculate_dilution(
    stock_concentration: float,
    target_concentration: float,
    final_volume_ml: float
) -> dict[str, float]:
    """Calculate stock and diluent volumes for a dilution."""

    values = (
        stock_concentration,
        target_concentration,
        final_volume_ml
    )

    if not all(math.isfinite(value) for value in values):
        raise ValueError("Inputs must be finite numbers.")

    if stock_concentration <= 0:
        raise ValueError("Stock concentration must be positive.")

    if target_concentration < 0:
        raise ValueError("Target concentration cannot be negative.")

    if target_concentration > stock_concentration:
        raise ValueError(
            "Target concentration cannot exceed stock concentration."
        )

    if final_volume_ml <= 0:
        raise ValueError("Final volume must be positive.")

    stock_volume_ml = (
        target_concentration * final_volume_ml
        / stock_concentration
    )

    diluent_volume_ml = final_volume_ml - stock_volume_ml

    return {
        "stock_concentration": stock_concentration,
        "target_concentration": target_concentration,
        "final_volume_ml": final_volume_ml,
        "stock_volume_ml": stock_volume_ml,
        "diluent_volume_ml": diluent_volume_ml
    }

# ==========================================
# Additional scientific calculations
# ==========================================

def validate_nonnegative(**values):

    for name, value in values.items():

        if not math.isfinite(value) or value < 0:
            raise ValueError(
                f"{name} must be finite and nonnegative."
            )


def calculate_protein_mass(
    concentration_mg_ml: float,
    volume_ml: float
) -> float:

    validate_nonnegative(
        concentration=concentration_mg_ml,
        volume=volume_ml
    )

    return concentration_mg_ml * volume_ml


def calculate_protein_recovery(
    initial_mass_mg: float,
    final_mass_mg: float
) -> float:

    validate_nonnegative(
        initial_mass=initial_mass_mg,
        final_mass=final_mass_mg
    )

    if initial_mass_mg == 0:
        raise ValueError(
            "Initial protein mass must be positive."
        )

    return (final_mass_mg / initial_mass_mg) * 100


def calculate_fold_concentration(
    initial_concentration: float,
    final_concentration: float
) -> float:

    validate_nonnegative(
        initial_concentration=initial_concentration,
        final_concentration=final_concentration
    )

    if initial_concentration == 0:
        raise ValueError(
            "Initial concentration must be positive."
        )

    return final_concentration / initial_concentration


def calculate_molarity(
    mass_g: float,
    molecular_weight_g_mol: float,
    volume_l: float
) -> float:

    validate_nonnegative(
        mass=mass_g,
        molecular_weight=molecular_weight_g_mol,
        volume=volume_l
    )

    if molecular_weight_g_mol == 0 or volume_l == 0:
        raise ValueError(
            "Molecular weight and volume must be positive."
        )

    return (
        mass_g / molecular_weight_g_mol
    ) / volume_l
