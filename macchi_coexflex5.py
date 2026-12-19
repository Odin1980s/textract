"""Illustrative five-layer film recipe calculator for a Macchi COEXFLEX 5.

Material properties and line capacities are example values from the supplied
template. Verify them against current supplier and machine documentation before
using the results for production.
"""

import math
from typing import Any


SIBUR_DB = {
    "SIBUR LDPE 15803-020": {
        "type": "LDPE",
        "density_solid": 0.919,
        "density_melt": 0.755,
        "mfi": 2.0,
        "temp_range": (165, 195),
    },
    "SIBUR LDPE 15303-003": {
        "type": "LDPE",
        "density_solid": 0.921,
        "density_melt": 0.758,
        "mfi": 0.3,
        "temp_range": (175, 205),
    },
    "SIBUR LDPE 10803-020": {
        "type": "LDPE",
        "density_solid": 0.918,
        "density_melt": 0.754,
        "mfi": 2.0,
        "temp_range": (160, 190),
    },
    "SIBUR LDPE 17703-010": {
        "type": "LDPE",
        "density_solid": 0.920,
        "density_melt": 0.756,
        "mfi": 1.0,
        "temp_range": (170, 200),
    },
    "SIBUR LLDPE LL 09200 FE": {
        "type": "LLDPE (C4)",
        "density_solid": 0.918,
        "density_melt": 0.752,
        "mfi": 2.0,
        "temp_range": (190, 220),
    },
    "SIBUR LLDPE LL 10200 FE": {
        "type": "LLDPE (C4)",
        "density_solid": 0.920,
        "density_melt": 0.754,
        "mfi": 2.0,
        "temp_range": (190, 220),
    },
    "SIBUR LLDPE LL 09100 FE": {
        "type": "LLDPE (C4)",
        "density_solid": 0.918,
        "density_melt": 0.752,
        "mfi": 1.0,
        "temp_range": (195, 225),
    },
    "SIBUR mLLDPE MLL 10183 FE": {
        "type": "mLLDPE (C6)",
        "density_solid": 0.918,
        "density_melt": 0.750,
        "mfi": 1.0,
        "temp_range": (200, 230),
    },
    "SIBUR mLLDPE MLL 10273 FE": {
        "type": "mLLDPE (C6)",
        "density_solid": 0.927,
        "density_melt": 0.760,
        "mfi": 1.0,
        "temp_range": (200, 230),
    },
    "SIBUR mLLDPE MLL 10353 FE": {
        "type": "mLLDPE (C6)",
        "density_solid": 0.935,
        "density_melt": 0.768,
        "mfi": 1.0,
        "temp_range": (205, 235),
    },
    "SIBUR HDPE HD 03580 FE": {
        "type": "HDPE",
        "density_solid": 0.958,
        "density_melt": 0.785,
        "mfi": 0.3,
        "temp_range": (195, 225),
    },
    "SIBUR HDPE HD 05540 FE": {
        "type": "HDPE",
        "density_solid": 0.954,
        "density_melt": 0.782,
        "mfi": 0.5,
        "temp_range": (195, 225),
    },
    "SIBUR HDPE 293-285D": {
        "type": "HDPE",
        "density_solid": 0.958,
        "density_melt": 0.785,
        "mfi": 0.3,
        "temp_range": (195, 225),
    },
    "SIBUR HDPE HD 10530 LB": {
        "type": "HDPE",
        "density_solid": 0.953,
        "density_melt": 0.780,
        "mfi": 1.0,
        "temp_range": (190, 220),
    },
    "SIBUR PE100 (модиф.)": {
        "type": "HDPE Bimodal",
        "density_solid": 0.949,
        "density_melt": 0.778,
        "mfi": 0.25,
        "temp_range": (200, 230),
    },
    "SIBUR PP H030 GP": {
        "type": "PP Homo",
        "density_solid": 0.900,
        "density_melt": 0.735,
        "mfi": 3.0,
        "temp_range": (210, 240),
    },
    "ADHESIVE (Типа Bynel/Yparex)": {
        "type": "Tie-Layer",
        "density_solid": 0.915,
        "density_melt": 0.750,
        "mfi": 2.5,
        "temp_range": (190, 220),
    },
    "EVOH (Барьерный слой)": {
        "type": "EVOH",
        "density_solid": 1.140,
        "density_melt": 0.960,
        "mfi": 1.6,
        "temp_range": (200, 225),
    },
    "PA6 (Полиамид)": {
        "type": "PA6",
        "density_solid": 1.130,
        "density_melt": 0.950,
        "mfi": 2.0,
        "temp_range": (235, 255),
    },
    "MASTERBATCH (Белый/Добавка)": {
        "type": "Additive",
        "density_solid": 1.350,
        "density_melt": 1.150,
        "mfi": 5.0,
        "temp_range": (180, 210),
    },
}


class MacchiCoexflex5:
    def __init__(
        self,
        screw_diameters: dict[str, float] | None = None,
        max_outputs: dict[str, float] | None = None,
    ) -> None:
        self.layers = ["A", "B", "C", "D", "E"]
        self.screw_diameters = screw_diameters or {
            "A": 55,
            "B": 55,
            "C": 65,
            "D": 55,
            "E": 55,
        }
        self.max_outputs = max_outputs or {
            "A": 120,
            "B": 120,
            "C": 180,
            "D": 120,
            "E": 120,
        }
        for layer in self.layers:
            if layer not in self.screw_diameters or layer not in self.max_outputs:
                raise ValueError(f"Нет параметров шнека или производительности для слоя {layer}.")
            if self.max_outputs[layer] <= 0:
                raise ValueError(f"Максимальная производительность слоя {layer} должна быть > 0.")

    @staticmethod
    def _normalize_percentages(
        values: list[float], description: str, warnings: list[str]
    ) -> list[float]:
        if not values or any(not math.isfinite(value) or value < 0 for value in values):
            raise ValueError(f"{description}: проценты должны быть конечными и неотрицательными.")
        total = sum(values)
        if total <= 0:
            raise ValueError(f"{description}: сумма процентов должна быть больше нуля.")
        if not math.isclose(total, 100.0, abs_tol=0.01):
            warnings.append(
                f"{description}: сумма ({total:.2f}%) не равна 100%; "
                "выполнена нормализация."
            )
        return [value * 100.0 / total for value in values]

    def calculate_recipe(
        self,
        film_width_mm: float,
        total_thickness_um: float,
        line_speed_m_min: float,
        recipe: dict[str, dict[str, Any]],
    ) -> tuple[dict[str, float], list[dict[str, Any]], list[dict[str, Any]], list[str]]:
        for name, value in (
            ("Ширина полотна", film_width_mm),
            ("Толщина", total_thickness_um),
            ("Скорость линии", line_speed_m_min),
        ):
            if not math.isfinite(value) or value <= 0:
                raise ValueError(f"{name} должна быть конечным числом больше нуля.")
        if set(recipe) != set(self.layers):
            raise ValueError("Рецепт должен содержать ровно пять слоев: A, B, C, D, E.")

        warnings: list[str] = []
        layer_shares = self._normalize_percentages(
            [recipe[layer]["thickness_share"] for layer in self.layers],
            "Сумма долей слоев",
            warnings,
        )
        layer_results: list[dict[str, Any]] = []
        total_output_kg_h = 0.0
        total_area_density_g_m2 = 0.0
        normalized_components: dict[str, list[dict[str, Any]]] = {}

        for layer, share_pct in zip(self.layers, layer_shares):
            layer_data = recipe[layer]
            components = layer_data.get("components", [])
            component_shares = self._normalize_percentages(
                [component["pct"] for component in components],
                f"Слой {layer}: сумма компонентов",
                warnings,
            )
            thickness_um = total_thickness_um * share_pct / 100.0
            inv_rho_solid = 0.0
            inv_rho_melt = 0.0
            weighted_log_mfi = 0.0
            min_temp = -math.inf
            max_temp = math.inf
            normalized_components[layer] = []

            for component, component_pct in zip(components, component_shares):
                material_name = component["material"]
                if material_name not in SIBUR_DB:
                    raise ValueError(f"Материал '{material_name}' не найден в базе.")
                material = SIBUR_DB[material_name]
                if material["mfi"] <= 0:
                    raise ValueError(f"ПТР материала '{material_name}' должен быть больше нуля.")
                weight = component_pct / 100.0
                inv_rho_solid += weight / material["density_solid"]
                inv_rho_melt += weight / material["density_melt"]
                weighted_log_mfi += weight * math.log(material["mfi"])
                min_temp = max(min_temp, material["temp_range"][0])
                max_temp = min(max_temp, material["temp_range"][1])
                normalized_components[layer].append(
                    {"material": material_name, "pct": component_pct}
                )

            rho_solid = 1.0 / inv_rho_solid
            rho_melt = 1.0 / inv_rho_melt
            effective_mfi = math.exp(weighted_log_mfi)
            layer_gsm = thickness_um * rho_solid
            output_kg_h = (
                film_width_mm
                / 1000.0
                * line_speed_m_min
                * 60.0
                * layer_gsm
                / 1000.0
            )
            load_pct = output_kg_h / self.max_outputs[layer] * 100.0
            total_area_density_g_m2 += layer_gsm
            total_output_kg_h += output_kg_h

            if load_pct > 95.0:
                warnings.append(
                    f"Перегрузка экструдера {layer}: {output_kg_h:.1f} кг/ч "
                    f"({load_pct:.1f}% от заданного максимума)."
                )
            elif 0 < load_pct < 15.0:
                warnings.append(
                    f"Низкая загрузка шнека {layer}: {load_pct:.1f}% "
                    "(проверьте допустимый режим работы)."
                )
            if min_temp > max_temp:
                warnings.append(
                    f"Слой {layer}: температурные окна компонентов не пересекаются."
                )
                temp_window = f"нет общего окна ({min_temp}-{max_temp}°C)"
            else:
                temp_window = f"{min_temp}-{max_temp}°C"

            layer_results.append(
                {
                    "Слой": layer,
                    "Шнек (мм)": self.screw_diameters[layer],
                    "Доля толщины (%)": share_pct,
                    "Толщина (мкм)": thickness_um,
                    "Плотность тв. (г/см³)": rho_solid,
                    "Плотность распл. (г/см³)": rho_melt,
                    "Расч. ПТР (г/10 мин)": effective_mfi,
                    "Производительность (кг/ч)": output_kg_h,
                    "Загрузка шнека (%)": load_pct,
                    "Окно температур": temp_window,
                }
            )

        for index in range(len(layer_results) - 1):
            first = layer_results[index]
            second = layer_results[index + 1]
            ratio = max(first["Расч. ПТР (г/10 мин)"], second["Расч. ПТР (г/10 мин)"]) / min(
                first["Расч. ПТР (г/10 мин)"], second["Расч. ПТР (г/10 мин)"]
            )
            if ratio > 3.5:
                warnings.append(
                    f"Слои {first['Слой']}/{second['Слой']}: отношение расчетных "
                    f"ПТР {ratio:.1f}; проверьте совместимость материалов и условия измерения."
                )

        material_outputs: dict[str, float] = {}
        for result in layer_results:
            for component in normalized_components[result["Слой"]]:
                material_name = component["material"]
                material_outputs[material_name] = material_outputs.get(material_name, 0.0) + (
                    result["Производительность (кг/ч)"] * component["pct"] / 100.0
                )

        material_results = [
            {
                "Марка материала": material,
                "Расход (кг/ч)": output,
                "Доля в рецептуре (%)": output / total_output_kg_h * 100.0,
            }
            for material, output in sorted(
                material_outputs.items(), key=lambda item: item[1], reverse=True
            )
        ]
        summary = {
            "Ширина полотна (мм)": film_width_mm,
            "Общая толщина (мкм)": total_thickness_um,
            "Скорость линии (м/мин)": line_speed_m_min,
            "Общая производительность (кг/ч)": total_output_kg_h,
            "Поверхностная плотность (г/м²)": total_area_density_g_m2,
            "Средняя плотность пленки (г/см³)": (
                total_area_density_g_m2 / total_thickness_um
            ),
        }
        return summary, layer_results, material_results, warnings


def print_table(rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    headers = list(rows[0])
    widths = {
        header: max(len(header), *(len(f"{row[header]:.2f}") if isinstance(row[header], float)
                                  else len(str(row[header])) for row in rows))
        for header in headers
    }
    print(" | ".join(header.ljust(widths[header]) for header in headers))
    print("-+-".join("-" * widths[header] for header in headers))
    for row in rows:
        print(
            " | ".join(
                (f"{value:.2f}" if isinstance(value, float) else str(value)).ljust(widths[header])
                for header, value in row.items()
            )
        )


def main() -> None:
    line = MacchiCoexflex5(
        screw_diameters={"A": 55, "B": 55, "C": 65, "D": 55, "E": 55},
        max_outputs={"A": 110, "B": 110, "C": 180, "D": 110, "E": 110},
    )
    test_recipe = {
        "A": {
            "thickness_share": 15.0,
            "components": [
                {"material": "SIBUR LDPE 15803-020", "pct": 70.0},
                {"material": "SIBUR mLLDPE MLL 10183 FE", "pct": 30.0},
            ],
        },
        "B": {
            "thickness_share": 20.0,
            "components": [
                {"material": "SIBUR LLDPE LL 09200 FE", "pct": 80.0},
                {"material": "SIBUR HDPE HD 03580 FE", "pct": 20.0},
            ],
        },
        "C": {
            "thickness_share": 30.0,
            "components": [
                {"material": "SIBUR HDPE HD 03580 FE", "pct": 60.0},
                {"material": "SIBUR LLDPE LL 09100 FE", "pct": 35.0},
                {"material": "MASTERBATCH (Белый/Добавка)", "pct": 5.0},
            ],
        },
        "D": {
            "thickness_share": 20.0,
            "components": [
                {"material": "SIBUR LLDPE LL 09200 FE", "pct": 80.0},
                {"material": "SIBUR HDPE HD 03580 FE", "pct": 20.0},
            ],
        },
        "E": {
            "thickness_share": 15.0,
            "components": [
                {"material": "SIBUR mLLDPE MLL 10183 FE", "pct": 85.0},
                {"material": "SIBUR LDPE 15803-020", "pct": 15.0},
            ],
        },
    }
    summary, layers, materials, warnings = line.calculate_recipe(
        film_width_mm=1400,
        total_thickness_um=60,
        line_speed_m_min=55,
        recipe=test_recipe,
    )

    print("=== СВОДНЫЕ ПАРАМЕТРЫ ЗАКАЗА ===")
    for key, value in summary.items():
        print(f"{key}: {value:.2f}")
    print("\n=== РАСЧЕТ ПО СЛОЯМ (MACCHI COEXFLEX 5) ===")
    print_table(layers)
    print("\n=== СВОДНАЯ ВЕДОМОСТЬ СЫРЬЯ ===")
    print_table(materials)
    if warnings:
        print("\n=== ПРЕДУПРЕЖДЕНИЯ ===")
        for warning in warnings:
            print(f"- {warning}")


if __name__ == "__main__":
    main()
