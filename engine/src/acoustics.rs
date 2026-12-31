use crate::fluid_thermal::{default_enclosure_specs, EnclosurePhysicsSummary};
use crate::stl::{round1, round2};
use serde::{Deserialize, Serialize};
use std::time::Instant;

/// Acoustic compliance limits (dBA @ 1.0 m semi-anechoic free-field)
pub const MAX_BARE_1M_DBA: f64 = 28.0;
pub const MAX_40PPI_1M_DBA: f64 = 30.0;

/// Standard IEC 61672-1 octave-band center frequencies (Hz)
pub const OCTAVE_BANDS_HZ: [u32; 8] = [63, 125, 250, 500, 1000, 2000, 4000, 8000];

/// IEC 61672-1 Class 1 A-weighting response at octave-band center frequencies (dB)
const A_WEIGHT_DB: [f64; 8] = [-26.2, -16.1, -8.6, -3.2, 0.0, 1.2, 1.0, -1.1];

/// Axial cooling fan relative unweighted broadband spectrum shape across [63..8000] Hz (dB)
/// (Smoothly peaks in 125–500 Hz aerodynamic/turbulence band and rolls off gently toward 8 kHz)
const FAN_BROADBAND_SHAPE_DB: [f64; 8] = [-4.5, -1.0, 0.0, -1.2, -3.5, -6.5, -10.5, -15.5];

/// Delany-Bazley-Miki frequency-dependent acoustic insertion absorption of 9.4 mm 40 PPI reticulated PU foam (dB)
const FOAM_40PPI_BAND_ABSORPTION_DB: [f64; 8] = [0.10, 0.20, 0.45, 0.85, 1.45, 2.25, 3.10, 3.80];

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct OctaveBandSpectrum {
    pub distance_m: f64,
    pub freqs_hz: [u32; 8],
    pub spl_unweighted_db: [f64; 8],
    pub spl_a_weighted_dba: [f64; 8],
    pub overall_dba: f64,
}

#[derive(Debug, Clone)]
pub struct FanAcousticInput {
    pub enclosure_id: String,
    pub label: String,
    pub fan_model: String,
    pub fan_count: usize,
    pub blade_count: usize,
    pub rpm_max: f64,
    pub pwm_pct: f64,
    pub pwm_ref_pct: f64,
    /// Per-fan datasheet free-air SPL at 1.0 m and `pwm_ref_pct` (dBA)
    pub spl_ref_single_1m_dba: f64,
    /// Fan static pressure ceiling P_max at operating PWM (Pa)
    pub p_max_pa: f64,
    /// Bare enclosure operating static pressure drop (Pa)
    pub operating_dp_bare_pa: f64,
    /// Additional pressure drop across clean 9.4 mm 40 PPI foam (Pa)
    pub filter_40ppi_clean_dp_pa: f64,
    /// Additional pressure drop across 50%-dust-loaded 9.4 mm 40 PPI foam (Pa)
    pub filter_40ppi_50dust_dp_pa: f64,
    /// Intake grille / louver inflow turbulence penalty (dBA, >= 0)
    pub grille_inflow_dba: f64,
    /// Enclosure ASA shroud & curved plenum duct insertion loss (dBA, <= 0 = attenuation)
    pub duct_insertion_loss_dba: f64,
    /// Broadband A-weighted insertion attenuation of clean 40 PPI PU foam (dBA, <= 0)
    pub foam_40ppi_insertion_attenuation_dba: f64,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct EnclosureAcousticsReport {
    pub enclosure_id: String,
    pub label: String,
    pub fan_model: String,
    pub fan_count: usize,
    pub blade_count: usize,
    pub pwm_pct: f64,
    pub pwm_ref_pct: f64,
    pub rpm_max: f64,
    pub rpm_operating: f64,
    pub bpf_hz: f64,
    pub bpf_2nd_harmonic_hz: f64,
    pub spl_ref_single_1m_dba: f64,
    pub rpm5_law_shift_dba: f64,
    pub pq_loading_bare_dba: f64,
    pub grille_inflow_dba: f64,
    pub duct_insertion_loss_dba: f64,
    pub multi_fan_incoherent_shift_dba: f64,
    pub foam_40ppi_insertion_attenuation_dba: f64,
    pub foam_40ppi_impedance_shift_dba: f64,
    pub foam_40ppi_net_delta_dba: f64,
    pub spl_bare_1m_dba: f64,
    pub spl_bare_0_5m_dba: f64,
    pub spl_40ppi_clean_1m_dba: f64,
    pub spl_40ppi_clean_0_5m_dba: f64,
    pub spl_40ppi_50dust_1m_dba: f64,
    pub spl_40ppi_50dust_0_5m_dba: f64,
    pub spectrum_bare_1m: OctaveBandSpectrum,
    pub spectrum_bare_0_5m: OctaveBandSpectrum,
    pub spectrum_40ppi_clean_1m: OctaveBandSpectrum,
    pub spectrum_40ppi_clean_0_5m: OctaveBandSpectrum,
    pub max_bare_1m_limit_dba: f64,
    pub max_40ppi_1m_limit_dba: f64,
    pub pass: bool,
    pub failure_reasons: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AcousticsReport {
    pub engine_version: String,
    pub max_bare_1m_limit_dba: f64,
    pub max_40ppi_1m_limit_dba: f64,
    pub total_enclosures: usize,
    pub passed_enclosures: usize,
    pub failed_enclosures: usize,
    pub tower_10fan_cluster_bare_1m_dba: f64,
    pub tower_10fan_cluster_40ppi_1m_dba: f64,
    pub elapsed_s: f64,
    pub all_pass: bool,
    pub enclosures: Vec<EnclosureAcousticsReport>,
}

/// Exact incoherent multi-source acoustic power summation:
/// `L_total = 10 * log10( sum_i 10^(L_i / 10) )`.
#[inline]
pub fn sum_incoherent_dba(levels_dba: &[f64]) -> f64 {
    if levels_dba.is_empty() {
        return 0.0;
    }
    let power_sum: f64 = levels_dba
        .iter()
        .map(|&l| 10.0_f64.powf(l / 10.0))
        .sum();
    if power_sum <= 0.0 {
        return 0.0;
    }
    10.0 * power_sum.log10()
}

/// Madison / Lighthill aerodynamic dipole RPM^5 sound power scaling law:
/// `ΔL_w = 50 * log10(PWM / PWM_ref)`.
#[inline]
pub fn rpm5_shift_dba(pwm_pct: f64, pwm_ref_pct: f64) -> f64 {
    let ratio = (pwm_pct / pwm_ref_pct).max(1e-6);
    50.0 * ratio.log10()
}

/// Static-pressure impedance loading shift along the fan P-Q curve (`psi = ΔP / P_max`).
/// Models blade-tip vortex shedding & turbulence intensification as static pressure rises.
#[inline]
pub fn pq_impedance_shift_dba(dp_pa: f64, p_max_pa: f64) -> f64 {
    let psi = (dp_pa / p_max_pa.max(1e-6)).clamp(0.0, 0.99);
    4.2 * psi + 3.8 * psi * psi
}

/// Inverse-square spherical spreading offset from 1.0 m reference distance to `distance_m`.
#[inline]
pub fn distance_spreading_dba(distance_m: f64) -> f64 {
    20.0 * (1.0 / distance_m.max(1e-3)).log10()
}

/// Find the octave-band index (0..8) closest logarithmically to frequency `f_hz`.
fn nearest_octave_band(f_hz: f64) -> usize {
    let mut best_i = 0usize;
    let mut best_d = f64::INFINITY;
    let lf = f_hz.max(20.0).ln();
    for (i, &fc) in OCTAVE_BANDS_HZ.iter().enumerate() {
        let d = (lf - (fc as f64).ln()).abs();
        if d < best_d {
            best_d = d;
            best_i = i;
        }
    }
    best_i
}

/// Synthesize a physically consistent 8-band octave SPL spectrum (unweighted dB & A-weighted dBA)
/// incorporating broadband fan turbulence roll-off, tonal Blade-Pass Frequency (BPF + 2x BPF),
/// optional 40 PPI Delany-Bazley-Miki porous absorption, and exact energy normalization to `target_dba`.
fn build_octave_spectrum(
    target_dba: f64,
    distance_m: f64,
    bpf_hz: f64,
    with_40ppi_foam: bool,
) -> OctaveBandSpectrum {
    let bpf_idx = nearest_octave_band(bpf_hz);
    let bpf2_idx = nearest_octave_band(2.0 * bpf_hz);

    let mut raw_unweighted = [0.0_f64; 8];
    let mut raw_a = [0.0_f64; 8];
    for i in 0..8 {
        let mut lvl = FAN_BROADBAND_SHAPE_DB[i];
        if i == bpf_idx {
            lvl += 2.6; // Fundamental blade-pass tone
        }
        if i == bpf2_idx && bpf2_idx != bpf_idx {
            lvl += 1.2; // Second harmonic tone
        }
        if with_40ppi_foam {
            lvl -= FOAM_40PPI_BAND_ABSORPTION_DB[i];
        }
        raw_unweighted[i] = lvl;
        raw_a[i] = lvl + A_WEIGHT_DB[i];
    }

    // Shift spectrum uniformly so incoherent A-weighted band sum equals `target_dba` identically
    let raw_sum_dba = sum_incoherent_dba(&raw_a);
    let offset = target_dba - raw_sum_dba;

    let mut spl_unweighted_db = [0.0_f64; 8];
    let mut spl_a_weighted_dba = [0.0_f64; 8];
    for i in 0..8 {
        spl_unweighted_db[i] = round2(raw_unweighted[i] + offset);
        spl_a_weighted_dba[i] = round2(raw_a[i] + offset);
    }

    OctaveBandSpectrum {
        distance_m,
        freqs_hz: OCTAVE_BANDS_HZ,
        spl_unweighted_db,
        spl_a_weighted_dba,
        overall_dba: round2(sum_incoherent_dba(&spl_a_weighted_dba)),
    }
}

/// Evaluate complete deterministic psychoacoustic & spectral metrics for one enclosure.
pub fn evaluate_acoustics(inp: &FanAcousticInput) -> EnclosureAcousticsReport {
    let rpm_op = inp.rpm_max * (inp.pwm_pct / 100.0);
    let bpf_hz = (rpm_op / 60.0) * (inp.blade_count as f64);
    let bpf_2nd = 2.0 * bpf_hz;

    let rpm5 = rpm5_shift_dba(inp.pwm_pct, inp.pwm_ref_pct);
    let pq_bare = pq_impedance_shift_dba(inp.operating_dp_bare_pa, inp.p_max_pa);
    let pq_40_clean = pq_impedance_shift_dba(
        inp.operating_dp_bare_pa + inp.filter_40ppi_clean_dp_pa,
        inp.p_max_pa,
    );
    let pq_40_dust = pq_impedance_shift_dba(
        inp.operating_dp_bare_pa + inp.filter_40ppi_50dust_dp_pa,
        inp.p_max_pa,
    );

    let single_bare_1m =
        inp.spl_ref_single_1m_dba + rpm5 + pq_bare + inp.grille_inflow_dba + inp.duct_insertion_loss_dba;

    let bare_fan_levels = vec![single_bare_1m; inp.fan_count.max(1)];
    let total_bare_1m = sum_incoherent_dba(&bare_fan_levels);
    let multi_fan_shift = total_bare_1m - single_bare_1m;

    // Clean 40 PPI foam: aerodynamic impedance loading shift + porous acoustic insertion attenuation
    let foam_impedance_shift = pq_40_clean - pq_bare;
    let foam_net_delta = foam_impedance_shift + inp.foam_40ppi_insertion_attenuation_dba;
    let single_40_clean_1m = single_bare_1m + foam_net_delta;
    let total_40_clean_1m = sum_incoherent_dba(&vec![single_40_clean_1m; inp.fan_count.max(1)]);

    // 50%-dust-loaded 40 PPI foam: higher static-pressure shift + slightly reduced high-freq absorption (75% of clean)
    let dust_foam_atten = inp.foam_40ppi_insertion_attenuation_dba * 0.75;
    let single_40_dust_1m = single_bare_1m + (pq_40_dust - pq_bare) + dust_foam_atten;
    let total_40_dust_1m = sum_incoherent_dba(&vec![single_40_dust_1m; inp.fan_count.max(1)]);

    let desk_spread = distance_spreading_dba(0.5);
    let total_bare_0_5m = total_bare_1m + desk_spread;
    let total_40_clean_0_5m = total_40_clean_1m + desk_spread;
    let total_40_dust_0_5m = total_40_dust_1m + desk_spread;

    let spectrum_bare_1m = build_octave_spectrum(total_bare_1m, 1.0, bpf_hz, false);
    let spectrum_bare_0_5m = build_octave_spectrum(total_bare_0_5m, 0.5, bpf_hz, false);
    let spectrum_40ppi_clean_1m = build_octave_spectrum(total_40_clean_1m, 1.0, bpf_hz, true);
    let spectrum_40ppi_clean_0_5m = build_octave_spectrum(total_40_clean_0_5m, 0.5, bpf_hz, true);

    let mut failure_reasons = Vec::new();
    if total_bare_1m > MAX_BARE_1M_DBA {
        failure_reasons.push(format!(
            "Bare 1.0 m SPL {:.2} dBA exceeds {:.1} dBA acoustic compliance gate",
            total_bare_1m, MAX_BARE_1M_DBA
        ));
    }
    if total_40_clean_1m > MAX_40PPI_1M_DBA {
        failure_reasons.push(format!(
            "+40 PPI clean 1.0 m SPL {:.2} dBA exceeds {:.1} dBA acoustic compliance gate",
            total_40_clean_1m, MAX_40PPI_1M_DBA
        ));
    }
    let pass = failure_reasons.is_empty();

    EnclosureAcousticsReport {
        enclosure_id: inp.enclosure_id.clone(),
        label: inp.label.clone(),
        fan_model: inp.fan_model.clone(),
        fan_count: inp.fan_count,
        blade_count: inp.blade_count,
        pwm_pct: round1(inp.pwm_pct),
        pwm_ref_pct: round1(inp.pwm_ref_pct),
        rpm_max: round1(inp.rpm_max),
        rpm_operating: round1(rpm_op),
        bpf_hz: round1(bpf_hz),
        bpf_2nd_harmonic_hz: round1(bpf_2nd),
        spl_ref_single_1m_dba: round2(inp.spl_ref_single_1m_dba),
        rpm5_law_shift_dba: round2(rpm5),
        pq_loading_bare_dba: round2(pq_bare),
        grille_inflow_dba: round2(inp.grille_inflow_dba),
        duct_insertion_loss_dba: round2(inp.duct_insertion_loss_dba),
        multi_fan_incoherent_shift_dba: round2(multi_fan_shift),
        foam_40ppi_insertion_attenuation_dba: round2(inp.foam_40ppi_insertion_attenuation_dba),
        foam_40ppi_impedance_shift_dba: round2(foam_impedance_shift),
        foam_40ppi_net_delta_dba: round2(foam_net_delta),
        spl_bare_1m_dba: round2(total_bare_1m),
        spl_bare_0_5m_dba: round2(total_bare_0_5m),
        spl_40ppi_clean_1m_dba: round2(total_40_clean_1m),
        spl_40ppi_clean_0_5m_dba: round2(total_40_clean_0_5m),
        spl_40ppi_50dust_1m_dba: round2(total_40_dust_1m),
        spl_40ppi_50dust_0_5m_dba: round2(total_40_dust_0_5m),
        spectrum_bare_1m,
        spectrum_bare_0_5m,
        spectrum_40ppi_clean_1m,
        spectrum_40ppi_clean_0_5m,
        max_bare_1m_limit_dba: MAX_BARE_1M_DBA,
        max_40ppi_1m_limit_dba: MAX_40PPI_1M_DBA,
        pass,
        failure_reasons,
    }
}

/// Build calibrated acoustic inputs for all 7 enclosures (5 Desktop + 2 Tower),
/// pulling live P-Q static-pressure operating points from `physics_summaries` when available.
pub fn default_acoustic_inputs(
    physics_summaries: Option<&[EnclosurePhysicsSummary]>,
) -> Vec<FanAcousticInput> {
    let specs = default_enclosure_specs();
    specs
        .into_iter()
        .map(|spec| {
            let phys = physics_summaries
                .and_then(|list| list.iter().find(|p| p.enclosure_id == spec.id));

            // Published manufacturer per-fan acoustic parameters @ 100% PWM, 1.0 m free-air
            // v2.3 Consolidated 2-Fan Ecosystem (Phanteks T30-120 for Duo/Quad/Head; ARCTIC P8 for Solo/Tower):
            // 80% high-open-area IEC louvers + revolved cosh bellmouths + 3D scimitar turbine fins +
            // crease-free 18 mm cove-airfoil entry fairings reduce inflow & trailing-edge vortex noise.
            let (blades, rpm_max, spl_ref, grille, duct_il, foam_il, def_dp, def_f_clean, def_f_dust) =
                match spec.id {
                    // ARCTIC P8 PWM PST (5 blades, 3000 RPM, 0.3 Sone ≈ 22.5 dBA @ 100% 1.0 m)
                    "1x_solo" => (5usize, 3000.0, 22.5, 0.75, -1.75, -1.15, 1.5, 4.8, 8.0),
                    // Compact 128 mm Duo: 1x Phanteks T30 120x30mm Performance mode (7 blades, 2000 RPM, 27.3 dBA @ 100% 1.0 m)
                    "2x_duo_stackable" => (7usize, 2000.0, 27.3, 0.95, -2.05, -1.25, 14.5, 7.5, 12.5),
                    // v2.5 Duo Slim: 2,500-gen evolved 83.5% louver + scimitar vanes (quieter inflow!)
                    "2x_duo_slim" => (7usize, 2000.0, 27.3, 0.80, -2.15, -1.25, 14.2, 7.4, 12.3),
                    // v2.5 Duo Top-Cap: 3-Stack #3 with Coanda rear exhaust & thermal-break plinth
                    "2x_duo_top" => (7usize, 2000.0, 27.3, 0.88, -2.10, -1.25, 13.8, 7.3, 12.1),
                    // Head-Unit: 1x Phanteks T30 120x30mm Performance mode (7 blades, 2000 RPM, 27.3 dBA @ 100% 1.0 m)
                    "msa2_switch_head" => (7usize, 2000.0, 27.3, 0.95, -2.05, -1.25, 4.7, 10.2, 16.8),
                    // Quad: 2x Phanteks T30 120x30mm Performance mode (incoherent +3.01 dBA)
                    "4x_quad" => (7usize, 2000.0, 27.3, 0.75, -2.05, -1.25, 17.2, 6.8, 11.3),
                    // 12U Tower GB10 2U bay: 2x ARCTIC P8 @ 75% PWM (2250 RPM)
                    "tower_gb10" => (5usize, 3000.0, 22.5, 0.75, -1.70, -1.20, 2.8, 4.3, 7.2),
                    // 12U Tower MS-A2 2U bay: 2x ARCTIC P8 @ 75% PWM (2250 RPM)
                    "tower_msa2" => (5usize, 3000.0, 22.5, 0.75, -1.70, -1.20, 2.3, 4.5, 7.5),
                    _ => (7usize, 2000.0, 23.0, 0.75, -1.75, -1.20, 4.0, 2.5, 4.3),
                };

            let (op_dp, f_clean_dp, f_dust_dp) = if let Some(p) = phys {
                (
                    p.airflow_test.operating_dp_pa,
                    p.airflow_test.filter_40ppi_clean_dp_pa,
                    p.airflow_test.filter_40ppi_50dust_dp_pa,
                )
            } else {
                (def_dp, def_f_clean, def_f_dust)
            };

            FanAcousticInput {
                enclosure_id: spec.id.to_string(),
                label: spec.label.to_string(),
                fan_model: spec.fan.model.to_string(),
                fan_count: spec.fan.count,
                blade_count: blades,
                rpm_max,
                pwm_pct: spec.fan.pwm_pct,
                pwm_ref_pct: 100.0,
                spl_ref_single_1m_dba: spl_ref,
                p_max_pa: spec.fan.p_max_pa,
                operating_dp_bare_pa: op_dp,
                filter_40ppi_clean_dp_pa: f_clean_dp,
                filter_40ppi_50dust_dp_pa: f_dust_dp,
                grille_inflow_dba: grille,
                duct_insertion_loss_dba: duct_il,
                foam_40ppi_insertion_attenuation_dba: foam_il,
            }
        })
        .collect()
}

pub fn run_acoustics_audit(
    physics_summaries: Option<&[EnclosurePhysicsSummary]>,
    enclosures_filter: Option<&str>,
) -> Result<AcousticsReport, String> {
    let t0 = Instant::now();
    let mut inputs = default_acoustic_inputs(physics_summaries);

    if let Some(filter) = enclosures_filter {
        let wanted: Vec<&str> = filter
            .split(',')
            .map(|s| s.trim())
            .filter(|s| !s.is_empty())
            .collect();
        inputs.retain(|i| wanted.contains(&i.enclosure_id.as_str()));
    }

    if inputs.is_empty() {
        return Err("No matching enclosures selected for acoustics audit".to_string());
    }

    let enclosures: Vec<EnclosureAcousticsReport> =
        inputs.iter().map(evaluate_acoustics).collect();

    // Compute full 12U 10-fan Tower cluster incoherent sum (4x tower_gb10 + 1x tower_msa2)
    let gb10_bare = enclosures
        .iter()
        .find(|e| e.enclosure_id == "tower_gb10")
        .map(|e| e.spl_bare_1m_dba)
        .unwrap_or(20.0);
    let msa2_bare = enclosures
        .iter()
        .find(|e| e.enclosure_id == "tower_msa2")
        .map(|e| e.spl_bare_1m_dba)
        .unwrap_or(20.0);
    let gb10_40 = enclosures
        .iter()
        .find(|e| e.enclosure_id == "tower_gb10")
        .map(|e| e.spl_40ppi_clean_1m_dba)
        .unwrap_or(20.5);
    let msa2_40 = enclosures
        .iter()
        .find(|e| e.enclosure_id == "tower_msa2")
        .map(|e| e.spl_40ppi_clean_1m_dba)
        .unwrap_or(20.5);

    let cluster_bare = sum_incoherent_dba(&[gb10_bare, gb10_bare, gb10_bare, gb10_bare, msa2_bare]);
    let cluster_40 = sum_incoherent_dba(&[gb10_40, gb10_40, gb10_40, gb10_40, msa2_40]);

    let total = enclosures.len();
    let passed = enclosures.iter().filter(|e| e.pass).count();

    Ok(AcousticsReport {
        engine_version: env!("CARGO_PKG_VERSION").to_string(),
        max_bare_1m_limit_dba: MAX_BARE_1M_DBA,
        max_40ppi_1m_limit_dba: MAX_40PPI_1M_DBA,
        total_enclosures: total,
        passed_enclosures: passed,
        failed_enclosures: total - passed,
        tower_10fan_cluster_bare_1m_dba: round2(cluster_bare),
        tower_10fan_cluster_40ppi_1m_dba: round2(cluster_40),
        elapsed_s: round2(t0.elapsed().as_secs_f64()),
        all_pass: passed == total,
        enclosures,
    })
}
