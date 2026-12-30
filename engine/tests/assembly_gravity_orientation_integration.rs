use dgx_ci::mechanics_ci::{
    count_box_hits, count_mesh_intersections_in_roi, restore_clip_assembly, restore_desktop_bezel,
    restore_desktop_body, restore_desktop_gate, run_mechanics_audit,
};
use dgx_ci::stl::StlMesh;
use std::path::PathBuf;

fn repo_root() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .parent()
        .expect("engine/ parent is repo root")
        .to_path_buf()
}

#[test]
fn test_duo_and_quad_nafc1_connector_gravity_orientation_and_5dof_lock() {
    let repo = repo_root();
    let clip_raw = StlMesh::load(
        &repo.join("desktop_stack/stls/optional/DGX_Stack_Optional_NAFC1_Rear_Clip.stl"),
    )
    .expect("load NA-FC1 Rear Clip STL");

    // 1. Pre-oriented print orientation check: bottom floor flat at Z = 0, height = 52.0 mm
    assert!(
        clip_raw.bbox_min[2].abs() < 0.05,
        "NA-FC1 clip STL must sit flat on print bed Z=0, got {:.3}",
        clip_raw.bbox_min[2]
    );
    let clip_h = clip_raw.bbox_max[2] - clip_raw.bbox_min[2];
    assert!(
        (clip_h - 52.0).abs() < 0.2,
        "NA-FC1 clip height must be 52.0 mm, got {:.2}",
        clip_h
    );

    // 2. Verify BOTH Duo (@ Z=44.0..96.0) and Quad (@ Z=94.0..146.0) connectors!
    for (name, body_rel, gate_rel, z_clip, pwm_z_bounds) in [
        (
            "2x_duo",
            "desktop_stack/stls/duo/DGX_Stack_Duo_Monolith_Body.stl",
            "desktop_stack/stls/duo/DGX_Stack_Duo_Rear_Cable_Gate.stl",
            44.0_f64,
            vec![(29.8_f64, 36.2_f64)],
        ),
        (
            "4x_quad",
            "desktop_stack/stls/quad/DGX_Stack_Quad_Monolith_Body.stl",
            "desktop_stack/stls/quad/DGX_Stack_Quad_Rear_Cable_Gate.stl",
            94.0_f64,
            vec![(29.15_f64, 35.55_f64), (150.15_f64, 156.55_f64)],
        ),
    ] {
        let body = restore_desktop_body(&StlMesh::load(&repo.join(body_rel)).unwrap());
        let gate = restore_desktop_gate(&StlMesh::load(&repo.join(gate_rel)).unwrap(), 0.8);
        let clip = restore_clip_assembly(&clip_raw, z_clip);

        // 2a. 100% Vertical Gate Engagement (ZERO floating overhang above or below Rear Gate!)
        assert!(
            clip.bbox_min[2] >= gate.bbox_min[2] - 0.05
                && clip.bbox_max[2] <= gate.bbox_max[2] + 0.05,
            "{name}: clip Z=[{:.2}, {:.2}] must lie 100% inside gate Z=[{:.2}, {:.2}]",
            clip.bbox_min[2],
            clip.bbox_max[2],
            gate.bbox_min[2],
            gate.bbox_max[2]
        );

        // 2b. Zero overlap with module PWM wire exit grooves
        for (p_lo, p_hi) in pwm_z_bounds {
            assert!(
                clip.bbox_max[2] < p_lo - 1.0 || clip.bbox_min[2] > p_hi + 1.0,
                "{name}: clip Z=[{:.1}, {:.1}] blocks PWM groove Z=[{:.1}, {:.1}]",
                clip.bbox_min[2],
                clip.bbox_max[2],
                p_lo,
                p_hi
            );
        }

        // 2c. Zero-flex vertical slide-in from above (dz = +80 -> 0 mm)
        for dz in [80.0_f64, 60.0, 40.0, 20.0, 10.0, 4.0, 1.0, 0.0] {
            let cs = clip.transformed(|p| [p[0], p[1], p[2] + dz]);
            let hb = count_mesh_intersections_in_roi(
                &body,
                &cs,
                [-106.0, 28.0, z_clip - 2.0 + dz],
                [-72.0, 62.0, z_clip + 56.0 + dz],
            );
            let hg = count_mesh_intersections_in_roi(
                &gate,
                &cs,
                [-106.0, 28.0, z_clip - 2.0 + dz],
                [-72.0, 62.0, z_clip + 56.0 + dz],
            );
            assert_eq!(
                hb + hg,
                0,
                "{name}: clip slide-on collision at dz=+{dz:.1} mm (body={hb}, gate={hg})"
            );
        }

        // 2d. GRAVITY (-Z) Blind Bottom Stop + 5-DOF Retention Lock!
        let rmin = [-106.0, 26.0, z_clip - 6.0];
        let rmax = [-74.0, 64.0, z_clip + 56.0];
        let grav_hits = count_mesh_intersections_in_roi(
            &gate,
            &clip.transformed(|p| [p[0], p[1], p[2] - 2.0]),
            rmin,
            rmax,
        );
        assert!(
            grav_hits > 0,
            "{name}: NA-FC1 clip MUST be stopped against -Z gravity by Rear Gate blind floor shelf!"
        );

        let lock_nx = count_mesh_intersections_in_roi(
            &gate,
            &clip.transformed(|p| [p[0] - 1.5, p[1], p[2]]),
            rmin,
            rmax,
        );
        let lock_px = count_mesh_intersections_in_roi(
            &gate,
            &clip.transformed(|p| [p[0] + 1.5, p[1], p[2]]),
            rmin,
            rmax,
        );
        let lock_py = count_mesh_intersections_in_roi(
            &gate,
            &clip.transformed(|p| [p[0], p[1] + 2.0, p[2]]),
            rmin,
            rmax,
        );
        let lock_ny = count_mesh_intersections_in_roi(
            &body,
            &clip.transformed(|p| [p[0], p[1] - 2.0, p[2]]),
            rmin,
            rmax,
        );
        let lock_diag = count_mesh_intersections_in_roi(
            &body,
            &clip.transformed(|p| [p[0] - 2.0, p[1] - 2.0, p[2]]),
            rmin,
            rmax,
        );
        assert!(lock_nx > 0, "{name}: clip failed -X pull-out lock");
        assert!(lock_px > 0, "{name}: clip failed +X push lock");
        assert!(lock_py > 0, "{name}: clip failed +Y pull-out lock");
        assert!(lock_ny > 0, "{name}: clip failed -Y body-stop lock");
        assert!(lock_diag > 0, "{name}: clip failed (-X,-Y) diagonal body-stop lock");

        // 2e. Combined Rear Gate + seated Clip rigid drop-in onto Body (works without unstacking!)
        for dy in [22.0_f64, 14.0, 6.0, 0.0] {
            let hc = count_mesh_intersections_in_roi(
                &body,
                &clip.transformed(|p| [p[0], p[1] + dy, p[2] + 5.0]),
                [-106.0, 26.0, z_clip],
                [-74.0, 86.0, z_clip + 60.0],
            );
            assert_eq!(hc, 0, "{name}: Gate+Clip insert hit Body at dy=+{dy:.1}");
        }
        for dz in [5.0_f64, 2.5, 0.0] {
            let hc = count_mesh_intersections_in_roi(
                &body,
                &clip.transformed(|p| [p[0], p[1], p[2] + dz]),
                [-106.0, 26.0, z_clip - 2.0],
                [-74.0, 64.0, z_clip + 60.0],
            );
            assert_eq!(hc, 0, "{name}: Gate+Clip vertical drop hit Body at dz=+{dz:.1}");
        }
    }

    // 3. Regression guard: the old broken Duo placement (Z=68.0..120.0) MUST fail gate engagement!
    let duo_gate = restore_desktop_gate(
        &StlMesh::load(&repo.join("desktop_stack/stls/duo/DGX_Stack_Duo_Rear_Cable_Gate.stl"))
            .unwrap(),
        0.8,
    );
    let broken_clip = restore_clip_assembly(&clip_raw, 68.0);
    assert!(
        broken_clip.bbox_max[2] > duo_gate.bbox_max[2] + 20.0,
        "Regression check: Z=68.0 clip must overhang Duo gate top by >20 mm"
    );
}

#[test]
fn test_all_desktop_cross_module_stacking_gravity_and_4way_interlock() {
    let repo = repo_root();
    let solo = (
        "1x_solo",
        84.0_f64,
        restore_desktop_body(
            &StlMesh::load(&repo.join("desktop_stack/stls/solo/DGX_Stack_Solo_Monolith_Body.stl"))
                .unwrap(),
        ),
    );
    let duo = (
        "2x_duo",
        128.0_f64,
        restore_desktop_body(
            &StlMesh::load(&repo.join("desktop_stack/stls/duo/DGX_Stack_Duo_Monolith_Body.stl"))
                .unwrap(),
        ),
    );
    let quad = (
        "4x_quad",
        246.6_f64,
        restore_desktop_body(
            &StlMesh::load(&repo.join("desktop_stack/stls/quad/DGX_Stack_Quad_Monolith_Body.stl"))
                .unwrap(),
        ),
    );
    let head = (
        "msa2_switch_head",
        144.0_f64,
        restore_desktop_body(
            &StlMesh::load(
                &repo.join("desktop_stack/stls/msa2_switch_head/DGX_Stack_MSA2Switch_Monolith_Body.stl"),
            )
            .unwrap(),
        ),
    );

    let pairs = [
        (&solo, &solo),
        (&duo, &duo),
        (&duo, &solo),
        (&quad, &duo),
        (&solo, &head),
        (&duo, &head),
        (&quad, &head),
    ];

    for ((b_name, z_top, bot), (t_name, _, top)) in pairs {
        // Seated at Z = z_top + 0.05 mm -> 0 collisions
        let seated = top.transformed(|p| [p[0], p[1], p[2] + *z_top + 0.05]);
        let h_seat = count_mesh_intersections_in_roi(
            bot,
            &seated,
            [-149.0, -187.0, *z_top - 4.0],
            [84.5, 31.0, *z_top + 1.0],
        );
        assert_eq!(h_seat, 0, "{t_name} on {b_name}: seated collision ({h_seat})");

        // Gravity (-Z 0.6 mm) -> positive bearing support on top deck
        let grav = top.transformed(|p| [p[0], p[1], p[2] + *z_top - 0.6]);
        let h_grav = count_mesh_intersections_in_roi(
            bot,
            &grav,
            [-149.0, -187.0, *z_top - 4.5],
            [84.5, 31.0, *z_top + 1.0],
        );
        assert!(h_grav > 0, "{t_name} on {b_name}: failed -Z gravity bearing");

        // 4-way lateral shear interlock (+X, -X, +Y, -Y @ 2.5 mm)
        for (dir, dx, dy) in [
            ("+X", 2.5_f64, 0.0_f64),
            ("-X", -2.5, 0.0),
            ("+Y", 0.0, 2.5),
            ("-Y", 0.0, -2.5),
        ] {
            let shifted = top.transformed(|p| [p[0] + dx, p[1] + dy, p[2] + *z_top + 0.05]);
            let h_lock = count_mesh_intersections_in_roi(
                bot,
                &shifted,
                [-152.0, -190.0, *z_top - 4.0],
                [87.5, 34.0, *z_top + 1.0],
            );
            assert!(
                h_lock > 0,
                "{t_name} on {b_name}: failed {dir} pyramidal shear interlock"
            );
        }
    }
}

#[test]
fn test_flagship_2x_duo_plus_head_full_stack_world_integration() {
    let repo = repo_root();
    let duo_body = restore_desktop_body(
        &StlMesh::load(&repo.join("desktop_stack/stls/duo/DGX_Stack_Duo_Monolith_Body.stl"))
            .unwrap(),
    );
    let duo_gate = restore_desktop_gate(
        &StlMesh::load(&repo.join("desktop_stack/stls/duo/DGX_Stack_Duo_Rear_Cable_Gate.stl"))
            .unwrap(),
        0.8,
    );
    let duo_bezel = restore_desktop_bezel(
        &StlMesh::load(&repo.join("desktop_stack/stls/duo/DGX_Stack_Duo_Side40PPI_Bezel.stl"))
            .unwrap(),
        -158.0,
        -10.0,
        128.0,
    );
    let duo_guard = restore_desktop_bezel(
        &StlMesh::load(
            &repo.join("desktop_stack/stls/duo/DGX_Stack_Duo_Orange_FilterGuard.stl"),
        )
        .unwrap(),
        -151.4,
        -10.0,
        128.0,
    );
    let head_body = restore_desktop_body(
        &StlMesh::load(
            &repo.join("desktop_stack/stls/msa2_switch_head/DGX_Stack_MSA2Switch_Monolith_Body.stl"),
        )
        .unwrap(),
    );
    let head_gate = restore_desktop_gate(
        &StlMesh::load(
            &repo.join("desktop_stack/stls/msa2_switch_head/DGX_Stack_MSA2Switch_Rear_Gate.stl"),
        )
        .unwrap(),
        6.6,
    );
    let clip = restore_clip_assembly(
        &StlMesh::load(
            &repo.join("desktop_stack/stls/optional/DGX_Stack_Optional_NAFC1_Rear_Clip.stl"),
        )
        .unwrap(),
        44.0,
    );

    // Tier offsets: Duo #1 @ Z=0, Duo #2 @ Z=128.05, Head @ Z=256.10
    let z_d2 = 128.05_f64;
    let z_hd = 256.10_f64;
    let d2_body = duo_body.transformed(|p| [p[0], p[1], p[2] + z_d2]);
    let d2_gate = duo_gate.transformed(|p| [p[0], p[1], p[2] + z_d2]);
    let d2_bezel = duo_bezel.transformed(|p| [p[0], p[1], p[2] + z_d2]);
    let d2_guard = duo_guard.transformed(|p| [p[0], p[1], p[2] + z_d2]);
    let hd_body = head_body.transformed(|p| [p[0], p[1], p[2] + z_hd]);
    let hd_gate = head_gate.transformed(|p| [p[0], p[1], p[2] + z_hd]);

    // 1. Zero inter-tier bezel/guard/gate collisions in full 3-tier flagship stack
    assert_eq!(
        count_mesh_intersections_in_roi(&duo_bezel, &d2_bezel, [-159.0, -187.0, 124.0], [-150.0, -9.0, 132.0]),
        0,
        "Duo #1 Bezel collided with Duo #2 Bezel"
    );
    assert_eq!(
        count_mesh_intersections_in_roi(&duo_guard, &d2_guard, [-152.0, -187.0, 124.0], [-147.0, -9.0, 132.0]),
        0,
        "Duo #1 Orange Guard collided with Duo #2 Orange Guard"
    );
    assert_eq!(
        count_mesh_intersections_in_roi(&d2_gate, &hd_gate, [-120.0, 12.0, 220.0], [85.0, 48.0, 270.0]),
        0,
        "Duo #2 Gate collided with Head Gate"
    );

    // 2. NA-FC1 clip on Duo #1 sits cleanly below Duo #2 with >= 30 mm headroom for PWM leads
    assert!(
        clip.bbox_max[2] <= z_d2 - 30.0,
        "Duo #1 NA-FC1 clip top ({:.1}) must clear Duo #2 bottom ({:.1}) by >= 30 mm",
        clip.bbox_max[2],
        z_d2
    );

    // 3. Duo #1 Rear Gate + attached NA-FC1 Clip lifts +5 mm & extracts straight out +Y WITHOUT unstacking Duo #2!
    let d1_gate_lifted = duo_gate.transformed(|p| [p[0], p[1], p[2] + 5.0]);
    let clip_lifted = clip.transformed(|p| [p[0], p[1], p[2] + 5.0]);
    assert_eq!(
        count_mesh_intersections_in_roi(&d2_body, &d1_gate_lifted, [-90.0, 10.0, 95.0], [85.0, 50.0, 140.0]),
        0,
        "Lifting Duo #1 Rear Gate +5 mm collided with stacked Duo #2!"
    );
    assert_eq!(
        count_mesh_intersections_in_roi(&d2_body, &clip_lifted, [-106.0, 28.0, 95.0], [-78.0, 62.0, 140.0]),
        0,
        "Lifting Duo #1 NA-FC1 Clip +5 mm collided with stacked Duo #2!"
    );

    // 4. Verify Duo #1 Bay 0 PWM exit corridor (Z=33.0) clears clip bottom (Z=44.0) completely
    assert_eq!(
        count_box_hits(&clip, [-89.7, 29.0, 30.0], [-84.1, 60.0, 36.0]),
        0,
        "Duo #1 NA-FC1 clip blocked Bay 0 PWM wire exit!"
    );

    // 5. Verify Head bottom rests solidly on Duo #2 top under -Z gravity
    let hd_grav = hd_body.transformed(|p| [p[0], p[1], p[2] - 0.65]);
    assert!(
        count_mesh_intersections_in_roi(&d2_body, &hd_grav, [-149.0, -187.0, z_hd - 5.0], [84.5, 31.0, z_hd + 2.0]) > 0,
        "Head failed -Z gravity bearing onto Duo #2"
    );
}

#[test]
fn test_full_8_assembly_mechanics_gravity_and_orientation_ci() {
    let repo = repo_root();
    let report = run_mechanics_audit(&repo).expect("run_mechanics_audit failed");
    assert_eq!(report.total_modules, 8, "Expected 4 Desktop + 4 Tower assemblies");
    assert!(
        report.all_pass,
        "Mechanics/Gravity/Orientation CI failed: {:?}",
        report
            .modules
            .iter()
            .filter(|m| !m.pass)
            .map(|m| (&m.module_id, &m.failure_reasons))
            .collect::<Vec<_>>()
    );

    let duo = report
        .modules
        .iter()
        .find(|m| m.module_id == "2x_duo")
        .expect("2x_duo report");
    assert_eq!(
        duo.optional_nafc1_clip_pass,
        Some(true),
        "2x_duo NA-FC1 clip connector MUST be verified and passing!"
    );
    let quad = report
        .modules
        .iter()
        .find(|m| m.module_id == "4x_quad")
        .expect("4x_quad report");
    assert_eq!(
        quad.optional_nafc1_clip_pass,
        Some(true),
        "4x_quad NA-FC1 clip connector MUST be verified and passing!"
    );
}
