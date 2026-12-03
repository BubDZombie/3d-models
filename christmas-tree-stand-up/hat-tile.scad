/* [Continuum Ratio: Tile(a, b)] */
// Slider from 0.0 (Chevron) to 1.0 (Comet), where b = 1 - a. Ignored if use_preset != "Custom Slider".
ratio_t = 0.3660254; // [0:0.001:1]

// Quick presets for famous shapes in the Tile(a, b) continuum
use_preset = "Hat"; // ["Custom Slider", "Chevron (0, 1)", "Hat (1, sqrt(3))", "Equilateral / Spectre Base (1, 1)", "Turtle (sqrt(3), 1)", "Comet (1, 0)"]

// Base scale multiplier (mm per unit edge length)
unit_scale = 15; // [1:0.5:100]

// Flip handedness (Hat tilings require ~12.7% reflected tiles)
mirror_tile = false;

/* [Stroke & Extrusion (Photoshop Style)] */
// Extrusion height along Z (mm)
height = 5.0; // [0.2:0.2:50]

// Width of the perimeter stroke (mm). Set >= tile radius for a solid tile.
stroke_thickness = 2.4; // [0.2:0.1:20]

// Where the stroke sits relative to the true mathematical boundary
stroke_position = "Inside"; // ["Inside", "Center", "Outside"]

// Corner style for outward-expanding strokes (Center or Outside)
corner_join = "Miter"; // ["Miter", "Round"]

/* [Fit & Resolution] */
// Optional outer clearance (mm) so 3D-printed tiles actually fit together
kerf_clearance = 0.0; // [0:0.05:0.5]

// Curve smoothness if Round corners are selected
$fn = 64;

// --- Parameter Resolution ---
ab_raw = 
    (use_preset == "Chevron (0, 1)")                    ? [0, 1] :
    (use_preset == "Hat") || (use_preset == "Hat (1, sqrt(3))") ? [1, sqrt(3)] :
    (use_preset == "Equilateral / Spectre Base (1, 1)") ? [1, 1] :
    (use_preset == "Turtle (sqrt(3), 1)")               ? [sqrt(3), 1] :
    (use_preset == "Comet (1, 0)")                      ? [1, 0] :
    [ratio_t, 1 - ratio_t]; // Custom Slider: continuous Tile(t, 1-t) morph

// Normalize by (a + b) when using presets vs slider so overall size stays consistent
norm_factor = (use_preset == "Custom Slider") ? 2.0 : 2.0 / (ab_raw[0] + ab_raw[1]);
a_len = ab_raw[0] * norm_factor * unit_scale;
b_len = ab_raw[1] * norm_factor * unit_scale;

// --- Core Geometry: 14-Step Vector Walk of Tile(a, b) ---
// Format: [edge_type (0 = length a, 1 = length b), angle_in_degrees]
// Derived directly from Craig Kaplan's canonical hat_outline coordinate chain.
edge_steps = [
    [1, 210], // 0:  b-edge
    [1, 330], // 1:  b-edge
    [0,   0], // 2:  a-edge (collinear pair part 1)
    [0,   0], // 3:  a-edge (collinear pair part 2 -> forms length 2a side)
    [0,  60], // 4:  a-edge
    [1, 330], // 5:  b-edge
    [1,  30], // 6:  b-edge
    [0, 120], // 7:  a-edge
    [0, 180], // 8:  a-edge
    [1,  90], // 9:  b-edge
    [1, 150], // 10: b-edge
    [0, 240], // 11: a-edge
    [0, 180], // 12: a-edge
    [0, 300]  // 13: a-edge (closes loop back to [0, 0])
];

// Recursive cumulative sum to convert step vectors into 2D polygon vertices
function walk_vertices(steps, a, b, idx = 0, acc = [0, 0]) =
    idx == len(steps) ? [] :
    let(
        len_i = (steps[idx][0] == 0) ? a : b,
        ang_i = steps[idx][1],
        next_pt = acc + [len_i * cos(ang_i), len_i * sin(ang_i)]
    )
    concat([acc], walk_vertices(steps, a, b, idx + 1, next_pt));

// Deduplicate near-zero-length edges (happens at endpoints Chevron a=0 or Comet b=0)
function clean_poly(pts, eps = 1e-5) = [
    for (i = [0 : len(pts) - 1])
        let(next_p = pts[(i + 1) % len(pts)])
        if (norm(pts[i] - next_p) > eps) pts[i]
];

// --- 2D Modules ---
module tile_ab_solid(a, b) {
    raw_pts = walk_vertices(edge_steps, a, b);
    pts = clean_poly(raw_pts);
    offset(delta = -kerf_clearance)
        polygon(points = pts);
}

module photoshop_stroke_2d(thickness, position = "Inside", join = "Miter") {
    outer_delta = (position == "Outside") ? thickness :
                  (position == "Center")  ? thickness / 2 : 0;
                  
    inner_delta = (position == "Inside")  ? -thickness :
                  (position == "Center")  ? -thickness / 2 : 0;

    difference() {
        // Outer boundary of the stroke
        if (outer_delta > 0) {
            if (join == "Round")
                offset(r = outer_delta) children();
            else
                offset(delta = outer_delta, chamfer = false) children();
        } else {
            children();
        }

        // Inner cutout of the stroke
        if (inner_delta < 0) {
            offset(delta = inner_delta) children();
        } else {
            children();
        }
    }
}

// --- Render 3D Tile ---
mirror([mirror_tile ? 1 : 0, 0, 0])
    linear_extrude(height = height, convexity = 10)
        photoshop_stroke_2d(
            thickness = stroke_thickness,
            position  = stroke_position,
            join      = corner_join
        )
            tile_ab_solid(a_len, b_len);