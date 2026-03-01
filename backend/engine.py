"""
Digital Twin Energy Intelligence Engine
========================================
Simulates campus energy, carbon, cost, and resilience for a
Smart Net-Zero University Campus.

All values are realistic estimates suitable for a mid-size
university campus (~40,000 m² gross floor area).
"""

import math
import random
from datetime import datetime, timedelta

# ─── Campus Building Definitions ───────────────────────────────────────────

BUILDINGS = [
    {
        'id': 'eng',
        'name': 'Engineering Hall',
        'area_m2': 6200,
        'base_kw': 185,
        'type': 'academic',
        'hvac_age_years': 8,
        'led_pct': 0.65,
        'occupancy_peak': 1200,
    },
    {
        'id': 'sci',
        'name': 'Science Complex',
        'area_m2': 7400,
        'base_kw': 220,
        'type': 'lab',
        'hvac_age_years': 12,
        'led_pct': 0.50,
        'occupancy_peak': 900,
    },
    {
        'id': 'lib',
        'name': 'Central Library',
        'area_m2': 4800,
        'base_kw': 95,
        'type': 'academic',
        'hvac_age_years': 5,
        'led_pct': 0.80,
        'occupancy_peak': 600,
    },
    {
        'id': 'stu',
        'name': 'Student Center',
        'area_m2': 3600,
        'base_kw': 110,
        'type': 'mixed',
        'hvac_age_years': 10,
        'led_pct': 0.55,
        'occupancy_peak': 1500,
    },
    {
        'id': 'adm',
        'name': 'Admin Building',
        'area_m2': 2800,
        'base_kw': 72,
        'type': 'office',
        'hvac_age_years': 6,
        'led_pct': 0.75,
        'occupancy_peak': 350,
    },
    {
        'id': 'spt',
        'name': 'Sports Facility',
        'area_m2': 5200,
        'base_kw': 140,
        'type': 'recreation',
        'hvac_age_years': 15,
        'led_pct': 0.40,
        'occupancy_peak': 800,
    },
    {
        'id': 'res',
        'name': 'Residence Halls',
        'area_m2': 8600,
        'base_kw': 195,
        'type': 'residential',
        'hvac_age_years': 9,
        'led_pct': 0.60,
        'occupancy_peak': 2200,
    },
    {
        'id': 'dc',
        'name': 'Data Center',
        'area_m2': 800,
        'base_kw': 280,
        'type': 'critical',
        'hvac_age_years': 3,
        'led_pct': 0.90,
        'occupancy_peak': 30,
    },
]

# ─── Baseline Campus Data (user-specified) ─────────────────────────────────

CAMPUS_BASELINE = {
    'annual_demand_kwh':        5_000_000,
    'peak_demand_kw':           1_200,
    'solar_capacity_kw':        3_000,
    'annual_solar_kwh':         2_200_000,
    'battery_kwh':              2_000,
    'grid_tariff_per_kwh':      8.0,        # ₹
    'grid_tariff_peak_per_kwh': 12.0,       # ₹
    'carbon_factor_kg_per_kwh': 0.82,
    'hvac_load_share':          0.40,
    'lighting_plug_share':      0.30,
    'other_load_share':         0.30,       # equipment / misc
}

# ─── Energy Source Definitions ─────────────────────────────────────────────

ENERGY_SOURCES = {
    'solar': {
        'installed_kw': CAMPUS_BASELINE['solar_capacity_kw'],   # 3 MW
        'panel_count': 10_000,
        'efficiency': 0.20,
        'degradation_per_year': 0.005,
        'age_years': 3,
        'performance_ratio': 0.65,      # soiling, wiring, inverter losses
    },
    'wind': {
        'installed_kw': 50,
        'turbine_count': 3,
        'capacity_factor': 0.28,
    },
    'battery': {
        'capacity_kwh': CAMPUS_BASELINE['battery_kwh'],        # 2 MWh
        'charge_pct': 0.70,
        'max_discharge_kw': 500,
        'round_trip_efficiency': 0.92,
    },
    'grid': {
        'carbon_intensity_kg_per_kwh': CAMPUS_BASELINE['carbon_factor_kg_per_kwh'],  # 0.82
        'cost_per_kwh': CAMPUS_BASELINE['grid_tariff_per_kwh'],                      # ₹8
        'peak_cost_per_kwh': CAMPUS_BASELINE['grid_tariff_peak_per_kwh'],             # ₹12
    },
}

# ─── Constants ─────────────────────────────────────────────────────────────

CARBON_OFFSET_TREES_PER_KG = 1 / 21.77  # trees/year equivalent
HOURS_IN_DAY = 24

# Load-share splits (user-specified)
HVAC_SHARE      = CAMPUS_BASELINE['hvac_load_share']          # 0.40
LIGHTING_SHARE  = CAMPUS_BASELINE['lighting_plug_share']      # 0.30
OTHER_SHARE     = CAMPUS_BASELINE['other_load_share']         # 0.30

# ─── Battery Rules (user-specified) ────────────────────────────────────────
# Battery can supply 5 % of annual load
BATTERY_ANNUAL_SUPPLY_KWH = CAMPUS_BASELINE['annual_demand_kwh'] * 0.05  # 250,000 kWh
# Battery can shave 10 % of peak demand
BATTERY_PEAK_SHAVE_KW     = CAMPUS_BASELINE['peak_demand_kw'] * 0.10     # 120 kW


# ─── Environmental Model ──────────────────────────────────────────────────

def get_weather(hour: int, day_of_year: int):
    """Generate plausible weather conditions for a given hour & day."""
    # Seasonal temperature curve (Northern hemisphere mid-latitude)
    seasonal_base = 15 + 12 * math.sin(2 * math.pi * (day_of_year - 80) / 365)
    # Diurnal swing
    diurnal = 5 * math.sin(2 * math.pi * (hour - 6) / 24)
    temp_c = seasonal_base + diurnal + random.gauss(0, 1.5)

    # Solar irradiance (W/m²)  — bell curve centred at noon
    if 6 <= hour <= 20:
        sun_angle = math.sin(math.pi * (hour - 6) / 14)
        cloud_factor = random.uniform(0.55, 1.0)
        # Seasonal scaling
        season_scale = 0.6 + 0.4 * math.sin(2 * math.pi * (day_of_year - 80) / 365)
        irradiance = 1000 * sun_angle * cloud_factor * max(0.3, season_scale)
    else:
        irradiance = 0.0

    # Wind speed (m/s)
    wind = max(0, random.gauss(4.5, 2.2))

    # Humidity
    humidity = min(95, max(25, 55 + random.gauss(0, 12)))

    return {
        'temperature_c': round(temp_c, 1),
        'irradiance_wm2': round(irradiance, 1),
        'wind_speed_ms': round(wind, 1),
        'humidity_pct': round(humidity, 1),
        'cloud_cover_pct': round(max(0, min(100, 100 - (irradiance / 10))), 0),
    }


# ─── Building Energy Model ────────────────────────────────────────────────

def building_hourly_consumption(building: dict, hour: int, temp_c: float,
                                 occupancy_scale: float = 1.0,
                                 lighting_plug_boost: float = 1.0):
    """Estimate hourly kW draw for a building, split by load category.

    Rules (user-specified):
      Temperature:  Each +1 °C above comfort → +6 % HVAC load
      Student pop:  Each +10 % students → +5 % lighting & plug loads
                    (passed in via `lighting_plug_boost`)
      Load shares:  HVAC 40 %  |  Lighting+Plug 30 %  |  Other 30 %
    """
    base = building['base_kw']

    # Occupancy profile by building type
    profiles = {
        'academic':    [0.15, 0.15, 0.15, 0.15, 0.15, 0.20, 0.40, 0.65, 0.90, 1.0,  1.0,  0.95, 0.85, 0.90, 0.95, 0.90, 0.70, 0.45, 0.30, 0.25, 0.20, 0.18, 0.15, 0.15],
        'lab':         [0.30, 0.30, 0.30, 0.30, 0.30, 0.30, 0.40, 0.60, 0.85, 0.95, 1.0,  1.0,  0.90, 0.95, 1.0,  0.95, 0.80, 0.60, 0.45, 0.35, 0.32, 0.30, 0.30, 0.30],
        'office':      [0.10, 0.10, 0.10, 0.10, 0.10, 0.12, 0.30, 0.70, 0.95, 1.0,  1.0,  0.95, 0.80, 0.90, 1.0,  0.95, 0.80, 0.40, 0.15, 0.12, 0.10, 0.10, 0.10, 0.10],
        'mixed':       [0.20, 0.18, 0.15, 0.15, 0.15, 0.18, 0.30, 0.55, 0.75, 0.85, 0.90, 1.0,  0.95, 0.90, 0.85, 0.80, 0.75, 0.70, 0.65, 0.55, 0.40, 0.30, 0.25, 0.22],
        'recreation':  [0.10, 0.08, 0.08, 0.08, 0.08, 0.15, 0.40, 0.60, 0.70, 0.75, 0.80, 0.75, 0.70, 0.65, 0.70, 0.80, 0.90, 1.0,  0.95, 0.85, 0.65, 0.40, 0.20, 0.12],
        'residential': [0.55, 0.45, 0.40, 0.38, 0.38, 0.42, 0.60, 0.80, 0.70, 0.50, 0.40, 0.38, 0.40, 0.42, 0.45, 0.50, 0.60, 0.75, 0.85, 0.90, 1.0,  0.95, 0.80, 0.65],
        'critical':    [0.92, 0.92, 0.93, 0.93, 0.93, 0.94, 0.95, 0.97, 1.0,  1.0,  1.0,  1.0,  1.0,  1.0,  1.0,  1.0,  0.99, 0.98, 0.97, 0.96, 0.95, 0.94, 0.93, 0.92],
    }
    profile = profiles.get(building['type'], profiles['mixed'])
    occ_factor = profile[hour % 24] * occupancy_scale

    # ── HVAC (40 %) — Temperature Rule: +6 % per °C above comfort ──
    comfort = 21.0
    temp_delta = abs(temp_c - comfort)
    hvac_mult = 1.0 + 0.06 * temp_delta
    hvac_kw = base * HVAC_SHARE * occ_factor * hvac_mult

    # ── Lighting + Plug (30 %) — Student Rule applied via boost ──
    led_eff = 1.0 - 0.20 * building['led_pct']
    lighting_kw = base * LIGHTING_SHARE * occ_factor * led_eff * lighting_plug_boost

    # ── Other / Equipment (30 %) ──
    other_kw = base * OTHER_SHARE * occ_factor

    # Jitter for realism
    noise = random.gauss(1.0, 0.03)

    kw = (hvac_kw + lighting_kw + other_kw) * noise
    return round(max(base * 0.08, kw), 2)


# ─── Renewable Generation Model ───────────────────────────────────────────

def solar_generation_kw(irradiance_wm2: float) -> float:
    src = ENERGY_SOURCES['solar']
    degraded_eff = src['efficiency'] * (1 - src['degradation_per_year'] * src['age_years'])
    fraction = irradiance_wm2 / 1000.0
    pr = src.get('performance_ratio', 1.0)
    return round(src['installed_kw'] * fraction * (degraded_eff / src['efficiency']) * pr, 2)


def wind_generation_kw(wind_speed_ms: float) -> float:
    src = ENERGY_SOURCES['wind']
    # Simplified power curve: cut-in 3 m/s, rated 12 m/s, cut-out 25 m/s
    if wind_speed_ms < 3:
        factor = 0
    elif wind_speed_ms < 12:
        factor = ((wind_speed_ms - 3) / 9) ** 2
    elif wind_speed_ms <= 25:
        factor = 1.0
    else:
        factor = 0
    return round(src['installed_kw'] * factor, 2)


# ─── Full Campus Snapshot ─────────────────────────────────────────────────

def campus_snapshot(dt: datetime = None, scenario_overrides: dict = None):
    """
    Generate a full campus energy snapshot for a single point in time.

    scenario_overrides dict can contain:
      - temperature_offset_c: float          – Temperature Change (°C)
      - population_change_pct: float (-100…+100) – Student Population Change (%)
      - solar_output_change_pct: float (-100…+100) – Solar Output Change (%)
      - grid_tariff_change_pct: float (-100…+100) – Grid Tariff Change (%)
      - equipment_failure: bool              – Equipment Failure event
      (legacy, still supported):
      - add_solar_kw: int
      - add_battery_kwh: int
      - hvac_upgrade_buildings: list[str]
      - led_retrofit_buildings: list[str]
      - occupancy_reduction_pct: float (0-100)
    """
    if dt is None:
        dt = datetime.now()
    overrides = scenario_overrides or {}

    hour = dt.hour
    day_of_year = dt.timetuple().tm_yday

    # Weather
    weather = get_weather(hour, day_of_year)
    temp = weather['temperature_c'] + overrides.get('temperature_offset_c', 0)
    weather['temperature_c'] = round(temp, 1)

    # Population / occupancy change  (positive = more students, negative = fewer)
    pop_change = overrides.get('population_change_pct', 0)
    occ_legacy = overrides.get('occupancy_reduction_pct', 0)  # legacy field
    occ_scale  = (1.0 + pop_change / 100.0) * (1.0 - occ_legacy / 100.0)
    occ_scale  = max(0.0, occ_scale)

    # Student Rule: each +10 % students → +5 % lighting & plug load
    # pop_change = 20 → lighting_plug_boost = 1.0 + (20/10)*0.05 = 1.10
    lighting_plug_boost = max(0.0, 1.0 + (pop_change / 10.0) * 0.05)

    # Equipment failure flag  — boosts critical & lab loads by 35%
    equip_failure = overrides.get('equipment_failure', False)

    # Per-building consumption
    building_data = []
    total_consumption_kw = 0
    for b in BUILDINGS:
        bld = dict(b)  # copy

        # Apply HVAC upgrade scenario
        if bld['id'] in overrides.get('hvac_upgrade_buildings', []):
            bld['hvac_age_years'] = 1  # simulate new HVAC

        # Apply LED retrofit scenario
        if bld['id'] in overrides.get('led_retrofit_buildings', []):
            bld['led_pct'] = 0.95

        kw = building_hourly_consumption(bld, hour, temp, occ_scale,
                                         lighting_plug_boost=lighting_plug_boost)

        # Equipment failure: critical & lab buildings spike +35%
        if equip_failure and bld['type'] in ('critical', 'lab'):
            kw *= 1.35
            kw = round(kw, 2)

        total_consumption_kw += kw

        building_data.append({
            'id': bld['id'],
            'name': bld['name'],
            'type': bld['type'],
            'consumption_kw': kw,
            'area_m2': bld['area_m2'],
            'eui_w_per_m2': round(kw * 1000 / bld['area_m2'], 1),
        })

    # Generation
    extra_solar = overrides.get('add_solar_kw', 0)
    effective_solar_installed = ENERGY_SOURCES['solar']['installed_kw'] + extra_solar
    solar_kw = solar_generation_kw(weather['irradiance_wm2'])
    if extra_solar > 0:
        solar_kw = round(solar_kw * (effective_solar_installed / ENERGY_SOURCES['solar']['installed_kw']), 2)

    # Solar Output Change (%): e.g. +20 → 20% more solar, -30 → cloudy/degraded
    solar_output_change = overrides.get('solar_output_change_pct', 0)
    if solar_output_change:
        solar_kw = round(solar_kw * (1 + solar_output_change / 100.0), 2)
        solar_kw = max(0, solar_kw)

    wind_kw = wind_generation_kw(weather['wind_speed_ms'])
    total_generation_kw = solar_kw + wind_kw

    # Battery  — Rule: can supply 5 % of annual load, shave 10 % peak demand
    battery = dict(ENERGY_SOURCES['battery'])
    extra_battery = overrides.get('add_battery_kwh', 0)
    battery['capacity_kwh'] += extra_battery

    net_kw = total_consumption_kw - total_generation_kw

    # Peak shaving: battery shaves up to BATTERY_PEAK_SHAVE_KW (120 kW) off net demand
    peak_shave = min(BATTERY_PEAK_SHAVE_KW, max(0, net_kw))
    grid_kw = max(0, net_kw - peak_shave)

    # Carbon
    grid_src = ENERGY_SOURCES['grid']
    is_peak = 8 <= hour <= 20
    carbon_kg_per_hour = grid_kw * grid_src['carbon_intensity_kg_per_kwh']

    # Grid Tariff Change (%): e.g. +25 → 25% tariff hike
    tariff_mult = 1.0 + overrides.get('grid_tariff_change_pct', 0) / 100.0
    eff_cost = grid_src['cost_per_kwh'] * tariff_mult
    eff_peak_cost = grid_src['peak_cost_per_kwh'] * tariff_mult
    cost_per_hour = grid_kw * (eff_peak_cost if is_peak else eff_cost)

    # Resilience score (0-100)
    battery_hours = (battery['capacity_kwh'] * battery['charge_pct']) / max(1, total_consumption_kw)
    renewable_ratio = total_generation_kw / max(1, total_consumption_kw)
    grid_dependency = grid_kw / max(1, total_consumption_kw)
    # How much of annual demand can battery cover  (rule: 5 %)
    battery_annual_cover_pct = min(100, battery['capacity_kwh'] / max(1, CAMPUS_BASELINE['annual_demand_kwh']) * 100 * 365)
    resilience = min(100, round(
        20 * min(1, battery_hours / 4) +        # battery autonomy (up to 4h)
        25 * min(1, renewable_ratio) +           # renewable coverage
        25 * (1 - min(1, grid_dependency)) +     # grid independence
        15 * min(1, battery_annual_cover_pct / 5) +  # battery annual supply rule
        15 * (1 - 0.02 * max(0, abs(temp - 21)))     # weather stability
    ))

    # Net-zero progress (anchored to baseline campus data)
    annual_consumption_est = CAMPUS_BASELINE['annual_demand_kwh']
    annual_generation_est = CAMPUS_BASELINE['annual_solar_kwh']
    net_zero_pct = min(100, round(annual_generation_est / max(1, annual_consumption_est) * 100, 1))

    return {
        'timestamp': dt.isoformat(),
        'weather': weather,
        'buildings': sorted(building_data, key=lambda x: -x['consumption_kw']),
        'energy': {
            'total_consumption_kw': round(total_consumption_kw, 1),
            'solar_generation_kw': solar_kw,
            'wind_generation_kw': wind_kw,
            'total_generation_kw': round(total_generation_kw, 1),
            'net_demand_kw': round(net_kw, 1),
            'grid_draw_kw': round(grid_kw, 1),
            'renewable_pct': round(total_generation_kw / max(1, total_consumption_kw) * 100, 1),
        },
        'battery': {
            'capacity_kwh': battery['capacity_kwh'],
            'charge_pct': round(battery['charge_pct'] * 100, 1),
            'stored_kwh': round(battery['capacity_kwh'] * battery['charge_pct'], 1),
            'autonomy_hours': round(battery_hours, 1),
            'peak_shave_kw': round(peak_shave, 1),
            'annual_supply_pct': round(min(5.0, battery['capacity_kwh'] * 365 / max(1, CAMPUS_BASELINE['annual_demand_kwh']) * 100), 1),
        },
        'carbon': {
            'current_kg_per_hour': round(carbon_kg_per_hour, 2),
            'daily_estimate_kg': round(carbon_kg_per_hour * 24 * 0.65, 1),  # weighted avg
            'annual_estimate_tonnes': round(carbon_kg_per_hour * 8760 * 0.65 / 1000, 1),
            'trees_equivalent': round(carbon_kg_per_hour * 8760 * 0.65 * CARBON_OFFSET_TREES_PER_KG, 0),
        },
        'cost': {
            'current_per_hour': round(cost_per_hour, 2),
            'daily_estimate': round(cost_per_hour * 24 * 0.7, 2),
            'monthly_estimate': round(cost_per_hour * 24 * 30 * 0.7, 0),
            'is_peak': is_peak,
        },
        'resilience': {
            'score': resilience,
            'battery_autonomy_hours': round(battery_hours, 1),
            'renewable_coverage_pct': round(renewable_ratio * 100, 1),
            'grid_dependency_pct': round(grid_dependency * 100, 1),
        },
        'net_zero': {
            'progress_pct': net_zero_pct,
            'target_year': 2030,
        },
    }


# ─── 24-Hour Profile ──────────────────────────────────────────────────────

def daily_profile(dt: datetime = None, scenario_overrides: dict = None):
    """Generate 24 hourly snapshots for the day."""
    if dt is None:
        dt = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    else:
        dt = dt.replace(hour=0, minute=0, second=0, microsecond=0)

    hours = []
    for h in range(24):
        snap = campus_snapshot(dt.replace(hour=h), scenario_overrides)
        hours.append({
            'hour': h,
            'label': f'{h:02d}:00',
            'consumption_kw': snap['energy']['total_consumption_kw'],
            'generation_kw': snap['energy']['total_generation_kw'],
            'solar_kw': snap['energy']['solar_generation_kw'],
            'wind_kw': snap['energy']['wind_generation_kw'],
            'grid_kw': snap['energy']['grid_draw_kw'],
            'carbon_kg': snap['carbon']['current_kg_per_hour'],
            'cost': snap['cost']['current_per_hour'],
            'temperature_c': snap['weather']['temperature_c'],
        })

    return hours


# ─── Scenario Comparison ──────────────────────────────────────────────────

def compare_scenarios(base_overrides: dict = None, new_overrides: dict = None):
    """
    Compare baseline vs scenario following the 9-step calculation pipeline:

      1. Adjust HVAC load based on temperature change
      2. Adjust lighting & plug load based on occupancy (student pop) change
      3. Recalculate total annual energy demand
      4. Adjust solar generation if solar change is given
      5. Calculate new grid consumption
      6. Calculate renewable %  =  Solar Generation / Total Demand
      7. Calculate annual cost  =  Grid Consumption × Tariff
      8. Calculate carbon emissions  =  Grid Consumption × Emission Factor
      9. Estimate peak demand impact
    """
    base_profile = daily_profile(scenario_overrides=base_overrides)
    new_profile  = daily_profile(scenario_overrides=new_overrides)

    # ── helper: extract daily & annual aggregates from a 24-h profile ──
    def _aggregate(profile, overrides=None):
        overrides = overrides or {}
        daily_demand   = sum(h['consumption_kw'] for h in profile)    # kWh/day
        daily_solar    = sum(h['solar_kw'] for h in profile)          # kWh/day
        daily_wind     = sum(h['wind_kw'] for h in profile)
        daily_gen      = sum(h['generation_kw'] for h in profile)
        daily_grid     = sum(h['grid_kw'] for h in profile)
        daily_carbon   = sum(h['carbon_kg'] for h in profile)         # kg/day
        daily_cost     = sum(h['cost'] for h in profile)              # ₹/day
        peak_demand_kw = max(h['consumption_kw'] for h in profile)    # step 9

        # Annual extrapolation (daily × 365)
        annual_demand  = daily_demand * 365
        annual_solar   = daily_solar * 365
        annual_grid    = daily_grid * 365
        annual_cost    = daily_cost * 365                             # step 7
        annual_carbon_kg = daily_carbon * 365                         # step 8
        annual_carbon_t  = annual_carbon_kg / 1000

        # Step 6: Renewable % = Solar Generation / Total Demand
        renewable_pct = round(annual_solar / max(1, annual_demand) * 100, 1)

        return {
            # daily
            'daily_demand_kwh':        round(daily_demand, 1),
            'daily_solar_kwh':         round(daily_solar, 1),
            'daily_grid_kwh':          round(daily_grid, 1),
            'daily_carbon_kg':         round(daily_carbon, 1),
            'daily_cost':              round(daily_cost, 2),
            # annual (steps 3-8)
            'annual_demand_kwh':       round(annual_demand, 0),
            'annual_solar_kwh':        round(annual_solar, 0),
            'annual_grid_kwh':         round(annual_grid, 0),
            'annual_cost':             round(annual_cost, 0),
            'annual_carbon_tonnes':    round(annual_carbon_t, 1),
            'renewable_pct':           renewable_pct,
            # step 9
            'peak_demand_kw':          round(peak_demand_kw, 1),
            # hourly detail
            'profile':                 profile,
        }

    base = _aggregate(base_profile, base_overrides)
    scen = _aggregate(new_profile, new_overrides)

    def pct_change(old, new_val):
        if old == 0:
            return 0
        return round((new_val - old) / old * 100, 1)

    return {
        'baseline': base,
        'scenario': scen,
        'impact': {
            # step 3 – demand
            'energy_change_pct':       pct_change(base['annual_demand_kwh'],
                                                  scen['annual_demand_kwh']),
            'energy_saved_kwh':        round(base['daily_demand_kwh'] -
                                             scen['daily_demand_kwh'], 1),
            # step 5 – grid
            'grid_change_pct':         pct_change(base['annual_grid_kwh'],
                                                  scen['annual_grid_kwh']),
            # step 6 – renewable %
            'renewable_change_pct':    round(scen['renewable_pct'] -
                                             base['renewable_pct'], 1),
            # step 7 – cost
            'cost_change_pct':         pct_change(base['annual_cost'],
                                                  scen['annual_cost']),
            'cost_saved':              round(base['daily_cost'] -
                                             scen['daily_cost'], 2),
            # step 8 – carbon
            'carbon_change_pct':       pct_change(base['annual_carbon_tonnes'],
                                                  scen['annual_carbon_tonnes']),
            'carbon_saved_kg':         round(base['daily_carbon_kg'] -
                                             scen['daily_carbon_kg'], 1),
            # step 9 – peak demand
            'peak_demand_change_pct':  pct_change(base['peak_demand_kw'],
                                                  scen['peak_demand_kw']),
        },
    }


# ─── AI Scenario Analysis ─────────────────────────────────────────────────

def generate_scenario_analysis(overrides, comparison):
    """
    Generate a structured AI analysis report for a given scenario.

    Returns dict with:
      - scenario_summary (str)
      - energy_impact (dict)
      - renewable_impact (dict)
      - financial_impact (dict)
      - carbon_impact (dict)
      - risk_level (str)       — Low / Moderate / High / Critical
      - recommendations (list of str)
      - strategic_insight (str)
    """
    overrides = overrides or {}
    impact = comparison['impact']
    base   = comparison['baseline']
    scen   = comparison['scenario']

    temp   = overrides.get('temperature_offset_c', 0)
    pop    = overrides.get('population_change_pct', 0)
    solar  = overrides.get('solar_output_change_pct', 0)
    tariff = overrides.get('grid_tariff_change_pct', 0)
    equip  = overrides.get('equipment_failure', False)

    # ── Scenario Summary ──
    parts = []
    if temp:
        parts.append(f"temperature {'increase' if temp > 0 else 'decrease'} of {abs(temp)}°C")
    if pop:
        parts.append(f"student population {'increase' if pop > 0 else 'decrease'} of {abs(pop)}%")
    if solar:
        parts.append(f"solar output {'increase' if solar > 0 else 'decrease'} of {abs(solar)}%")
    if tariff:
        parts.append(f"grid tariff {'hike' if tariff > 0 else 'reduction'} of {abs(tariff)}%")
    if equip:
        parts.append("equipment failure in critical systems")
    scenario_summary = ("This scenario simulates " + ", ".join(parts) + "."
                        if parts else "Baseline scenario — no changes applied.")

    # ── Energy Impact ──
    energy_impact = {
        'new_total_demand_kwh': round(scen['annual_demand_kwh']),
        'change_from_baseline_kwh': round(scen['annual_demand_kwh'] - base['annual_demand_kwh']),
        'change_pct': impact['energy_change_pct'],
        'new_peak_demand_kw': scen['peak_demand_kw'],
        'peak_change_pct': impact['peak_demand_change_pct'],
    }

    # ── Renewable Impact ──
    renewable_impact = {
        'solar_contribution_kwh': round(scen['annual_solar_kwh']),
        'baseline_solar_kwh': round(base['annual_solar_kwh']),
        'change_kwh': round(scen['annual_solar_kwh'] - base['annual_solar_kwh']),
        'renewable_pct': scen['renewable_pct'],
        'baseline_renewable_pct': base['renewable_pct'],
        'change_pp': impact['renewable_change_pct'],
    }

    # ── Financial Impact ──
    financial_impact = {
        'new_annual_cost': round(scen['annual_cost']),
        'baseline_annual_cost': round(base['annual_cost']),
        'cost_difference': round(scen['annual_cost'] - base['annual_cost']),
        'change_pct': impact['cost_change_pct'],
    }

    # ── Carbon Impact ──
    carbon_impact = {
        'total_emissions_tonnes': scen['annual_carbon_tonnes'],
        'baseline_emissions_tonnes': base['annual_carbon_tonnes'],
        'emission_change_tonnes': round(scen['annual_carbon_tonnes'] - base['annual_carbon_tonnes'], 1),
        'change_pct': impact['carbon_change_pct'],
    }

    # ── Risk Level ──
    # Score based on magnitude of adverse changes
    risk_score = 0
    if abs(impact['energy_change_pct']) > 30:
        risk_score += 3
    elif abs(impact['energy_change_pct']) > 15:
        risk_score += 2
    elif abs(impact['energy_change_pct']) > 5:
        risk_score += 1

    if abs(impact['cost_change_pct']) > 50:
        risk_score += 3
    elif abs(impact['cost_change_pct']) > 20:
        risk_score += 2
    elif abs(impact['cost_change_pct']) > 5:
        risk_score += 1

    if abs(impact['carbon_change_pct']) > 40:
        risk_score += 2
    elif abs(impact['carbon_change_pct']) > 15:
        risk_score += 1

    if equip:
        risk_score += 3

    if impact['peak_demand_change_pct'] > 20:
        risk_score += 2
    elif impact['peak_demand_change_pct'] > 10:
        risk_score += 1

    # ── Score → initial risk level ──
    if risk_score >= 8:
        risk_level = 'Critical'
        risk_detail = 'Multiple compounding factors push campus operations into a critical zone. Immediate mitigation measures are essential.'
    elif risk_score >= 5:
        risk_level = 'High'
        risk_detail = 'Significant operational and financial risk. Proactive measures recommended to avoid disruptions.'
    elif risk_score >= 2:
        risk_level = 'Moderate'
        risk_detail = 'Noticeable impact on campus energy profile. Monitoring and targeted actions advised.'
    else:
        risk_level = 'Low'
        risk_detail = 'Minimal impact on campus operations. No immediate action required.'

    # ── Additional threshold-based risk floor rules ──
    LEVEL_ORDER = {'Low': 0, 'Moderate': 1, 'High': 2, 'Critical': 3}
    def _elevate(current_level, new_level, detail_text):
        nonlocal risk_level, risk_detail
        if LEVEL_ORDER[new_level] > LEVEL_ORDER[current_level]:
            risk_level = new_level
            risk_detail = detail_text

    # Renewable % < 35% → at least Moderate
    if scen['renewable_pct'] < 35:
        _elevate(risk_level, 'Moderate',
                 f"Renewable share has dropped to {scen['renewable_pct']}% (below 35% threshold). "
                 'Increase solar self-consumption and consider additional RE capacity.')
    # Renewable % < 25% → at least High
    if scen['renewable_pct'] < 25:
        _elevate(risk_level, 'High',
                 f"Renewable share is critically low at {scen['renewable_pct']}% (below 25%). "
                 'Grid dependence is dangerously high — urgent renewable expansion needed.')

    # Peak Demand > 1.5 MW → at least High
    if scen['peak_demand_kw'] > 1500:
        _elevate(risk_level, 'High',
                 f"Peak demand has breached 1.5 MW ({scen['peak_demand_kw']} kW). "
                 'Risk of demand charges, transformer overload, and grid instability.')

    # Financial Stress Warning: Cost Increase > 15%
    financial_stress = False
    financial_stress_detail = ''
    if impact['cost_change_pct'] > 15:
        financial_stress = True
        financial_stress_detail = (
            f"Annual cost is projected to increase by {impact['cost_change_pct']}% "
            f"(+₹{round(scen['annual_cost'] - base['annual_cost']):,}). "
            'Budget reallocation or cost-mitigation measures are recommended.'
        )

    # ── AI Optimization Recommendations ──
    recommendations = []

    # Temperature rise → Smart HVAC scheduling
    if temp > 3:
        recommendations.append(
            f"🌡️ Smart HVAC Scheduling — A +{temp}°C rise increases HVAC load by ~{temp * 6}%. "
            "Deploy AI-driven HVAC scheduling: pre-cool buildings during off-peak hours using "
            "stored energy, raise setpoints by 1–2°C in low-occupancy zones, and enable "
            "demand-controlled ventilation to cut cooling energy by up to 20%."
        )
    elif temp > 0:
        recommendations.append(
            f"🌡️ Smart HVAC Scheduling — With a +{temp}°C increase, activate intelligent "
            "thermostat controls: widen dead-band by 1°C, schedule pre-cooling during early "
            "morning off-peak windows, and enable CO₂-based demand ventilation in lecture halls."
        )

    # Solar drop → Additional PV or storage
    if solar < -20:
        recommendations.append(
            f"☀️ Expand PV & Storage Capacity — Solar output is down {abs(solar)}%. "
            "Evaluate rooftop expansion potential to add 500 kW of additional PV panels, "
            "deploy 1 MWh of additional battery storage for peak-hour dispatch, and consider "
            "short-term green power purchase agreements (PPAs) to bridge the shortfall."
        )
    elif solar < 0:
        recommendations.append(
            f"☀️ Augment Solar & Storage — A {abs(solar)}% solar shortfall calls for "
            "prioritizing battery dispatch during peak tariff hours, cleaning existing panels "
            "to recover 3–5% efficiency, and exploring carport-mounted PV to supplement rooftop arrays."
        )

    # Occupancy increase → Efficiency retrofit
    if pop > 15:
        recommendations.append(
            f"🏫 Efficiency Retrofit — With {pop}% more students on campus, retrofit high-traffic "
            "buildings: install occupancy-sensing LED lighting, deploy smart power strips in "
            "lecture halls and libraries, upgrade to IE4-class motors in HVAC air handling units, "
            "and add sub-metering to identify wasteful consumption patterns."
        )
    elif pop > 0:
        recommendations.append(
            f"🏫 Efficiency Retrofit — A {pop}% student population increase raises lighting "
            "& plug loads. Install motion-sensor lighting in corridors, deploy managed power "
            "strips for computer labs, and conduct targeted energy audits in the busiest buildings."
        )

    # Grid tariff rise → Load shifting strategy
    if tariff > 15:
        recommendations.append(
            f"⚡ Load Shifting Strategy — Grid tariff is +{tariff}% higher. Shift flexible loads "
            "(EV charging, water heating, laundry) to off-peak windows (22:00–06:00), maximize "
            "solar self-consumption during daytime, and program battery discharge to cover "
            "peak-tariff hours (10:00–14:00, 18:00–22:00)."
        )
    elif tariff > 0:
        recommendations.append(
            f"⚡ Load Shifting Strategy — With a {tariff}% tariff increase, activate time-of-use "
            "load management: defer non-critical HVAC pre-heating to shoulder hours, schedule "
            "batch processes overnight, and use battery reserves to shave peak-rate exposure."
        )

    if equip:
        recommendations.append(
            "🔧 Emergency Response — Equipment failure detected. Activate backup generators "
            "for critical loads (labs, data centres), implement staged load-shedding for "
            "non-essential systems, and dispatch maintenance teams for rapid restoration. "
            "Review preventive maintenance schedules to reduce recurrence risk."
        )

    # Battery recommendation if demand rises
    if impact['energy_change_pct'] > 10:
        recommendations.append(
            "Increase battery cycling depth to supply a larger share of peak-hour demand "
            f"and reduce grid dependence (current peak shave: {BATTERY_PEAK_SHAVE_KW} kW)."
        )

    # Carbon recommendation if emissions rise significantly
    if impact['carbon_change_pct'] > 20:
        recommendations.append(
            "Procure verified carbon offsets or renewable energy certificates (RECs) to "
            "neutralize the additional carbon footprint."
        )

    # Ensure at least 3 recommendations
    defaults = [
        "Continuously monitor building-level sub-meters to identify and act on anomalies in real time.",
        "Evaluate rooftop expansion potential to add 500 kW of additional PV capacity.",
        "Conduct a campus-wide energy audit to identify retrofit opportunities in aging buildings.",
        "Negotiate long-term power purchase agreements (PPAs) with renewable generators.",
    ]
    while len(recommendations) < 3:
        for d in defaults:
            if d not in recommendations:
                recommendations.append(d)
                break
        else:
            break
    # Cap at 5
    recommendations = recommendations[:5]

    # ── Strategic Insight ──
    demand_delta = impact['energy_change_pct']
    cost_delta = impact['cost_change_pct']

    if risk_score >= 8:
        strategic_insight = (
            f"This scenario raises annual energy demand by {demand_delta}% and cost by {cost_delta}%. "
            "The campus must activate its resilience plan — combining battery reserves, "
            "demand response, and emergency procurement — to maintain continuity and "
            "protect its net-zero trajectory."
        )
    elif risk_score >= 5:
        strategic_insight = (
            f"Annual cost is projected to {'increase' if cost_delta > 0 else 'change'} by {abs(cost_delta)}% "
            f"with demand shifting by {demand_delta}%. Investing in additional solar capacity "
            "and advanced battery management could mitigate most of this impact while "
            "strengthening long-term energy independence."
        )
    elif risk_score >= 2:
        strategic_insight = (
            f"With a {abs(demand_delta)}% demand shift and {abs(cost_delta)}% cost variation, "
            "the campus energy system remains within manageable bounds. Incremental "
            "optimizations in HVAC scheduling and load management will preserve "
            "efficiency targets."
        )
    else:
        strategic_insight = (
            "The campus energy profile is largely unaffected. Continue optimizing operations "
            "and building reserves for higher-impact scenarios."
        )

    return {
        'scenario_summary': scenario_summary,
        'energy_impact': energy_impact,
        'renewable_impact': renewable_impact,
        'financial_impact': financial_impact,
        'carbon_impact': carbon_impact,
        'risk_level': risk_level,
        'risk_detail': risk_detail,
        'financial_stress': financial_stress,
        'financial_stress_detail': financial_stress_detail,
        'recommendations': recommendations,
        'strategic_insight': strategic_insight,
    }


# ─── Monthly Trend ────────────────────────────────────────────────────────

def monthly_trend():
    """Generate 12-month historical trend data anchored to campus baseline."""
    months = []
    now = datetime.now()
    # Monthly averages derived from annual baseline
    avg_monthly_kwh = CAMPUS_BASELINE['annual_demand_kwh'] / 12       # ~416,667 kWh
    avg_monthly_solar = CAMPUS_BASELINE['annual_solar_kwh'] / 12      # ~183,333 kWh
    carbon_factor = CAMPUS_BASELINE['carbon_factor_kg_per_kwh']       # 0.82
    tariff = CAMPUS_BASELINE['grid_tariff_per_kwh']                   # ₹8

    for i in range(11, -1, -1):
        dt = now - timedelta(days=30 * i)
        month_label = dt.strftime('%b')
        month_num = dt.month

        # Seasonal pattern: higher consumption in peak summer & winter
        seasonal = 1.0 + 0.15 * math.cos(2 * math.pi * (month_num - 1) / 12)
        consumption = avg_monthly_kwh * seasonal + random.gauss(0, 8000)

        # Solar generation: peaks in Mar-May, dips in monsoon (Jul-Sep)
        solar_seasonal = 0.6 + 0.4 * math.sin(2 * math.pi * (month_num - 4) / 12)
        generation = avg_monthly_solar * solar_seasonal + random.gauss(0, 5000)
        generation = max(0, generation)

        net_grid = max(0, consumption - generation)
        carbon = net_grid * carbon_factor / 1000            # tonnes
        cost = net_grid * tariff                             # ₹

        months.append({
            'month': month_label,
            'consumption_mwh': round(consumption / 1000, 1),
            'generation_mwh': round(generation / 1000, 1),
            'carbon_tonnes': round(max(0, carbon), 1),
            'cost_k': round(max(0, cost) / 1000, 1),
            'renewable_pct': round(generation / max(1, consumption) * 100, 1),
        })
    return months
