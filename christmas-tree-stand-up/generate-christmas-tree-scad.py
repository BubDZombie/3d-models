#!/usr/bin/env python3
"""
Generates a 100% gap-free aperiodic Turtle (Tile(sqrt(3), 1)) mosaic on the
exact [3.4.6.4] Laves kite lattice and writes out a complete OpenSCAD program
for the interlocking 2-piece Golden-Ratio Christmas Tree ornament.
"""

import math
import random
import sys
import time

sys.setrecursionlimit(5000)

# =====================================================================
# TWEAKABLE GENERATOR SETTINGS
# =====================================================================
TILE_SCALE = 5.4          # Uniform Turtle scale (mm). Smaller = more tiles in tree (try 4.2 - 6.5)
TOTAL_HEIGHT = 100.0      # Total ornament height (mm)
NUM_TIERS_DEFAULT = 2     # Default tiers in OpenSCAD (mesh covers both 2 and 3 tiers!)
FRAME_BORDER = 2.0        # Tree border width (mm)
PLATE_THICKNESS = 2.0     # Extrusion thickness (mm)
STROKE_THICKNESS = 0.85   # Inside stroke width per Turtle (shared interior web = 2x this)
OUTPUT_SCAD = "turtle_tree_ornament.scad"

# =====================================================================
# EXACT [3.4.6.4] KITE LATTICE GEOMETRY FOR THE TURTLE: Tile(sqrt(3), 1)
# =====================================================================
S3 = math.sqrt(3.0)
NORM_F = 2.0 / (S3 + 1.0)
B_LEN = 1.0 * NORM_F * TILE_SCALE
A_LEN = S3 * B_LEN

# Shift lattice origin to the visual center of the 100mm tree
ORIGIN_X_MM = 0.0
ORIGIN_Y_MM = 44.0

# Canonical closed 14-step perimeter walk of Tile(a, b): (0 = a-edge, 1 = b-edge), angle_deg
EDGE_STEPS = [
    (0,   0), (0,   0), (0,  60), (1, 330), (1,  30),
    (0, 120), (0, 180), (1,  90), (1, 150), (0, 240),
    (0, 180), (1, 270), (1, 210), (0, 300),
]

# 6 axial hex neighbor steps at 0, 60, 120, 180, 240, 300 degrees
HEX_DIRS = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]

POPCOUNT = getattr(int, "bit_count", lambda x: bin(x).count("1"))


def build_base_turtle_dim():
    """Walks dimensionless Turtle vertices where a = sqrt(3), b = 1.0."""
    verts = []
    x, y = 0.0, 0.0
    for etype, ang_deg in EDGE_STEPS:
        verts.append((x, y))
        length = S3 if etype == 0 else 1.0
        rad = math.radians(ang_deg)
        x += length * math.cos(rad)
        y += length * math.sin(rad)
    assert math.hypot(x, y) < 1e-9, "Polygon walk did not close!"
    return verts


BASE_VERTS_DIM = build_base_turtle_dim()


def transform_pt(pt, tx, ty, rot_deg, mir):
    mx = -pt[0] if mir else pt[0]
    my = pt[1]
    rad = math.radians(rot_deg)
    c, s = math.cos(rad), math.sin(rad)
    return (tx + mx * c - my * s, ty + mx * s + my * c)


def hex_center_dim(q, r):
    return ((2 * q + r) * S3, 3.0 * r)


def kite_centroid_dim(q, r, k):
    hx, hy = hex_center_dim(q, r)
    rad = math.radians(60 * k + 30)
    return (hx + 1.25 * math.cos(rad), hy + 1.25 * math.sin(rad))


def point_in_poly(pt, poly):
    px, py = pt
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > py) != (y2 > py):
            x_int = (x2 - x1) * (py - y1) / (y2 - y1) + x1
            if px < x_int:
                inside = not inside
    return inside


def kite_neighbors(q, r, k):
    """Exact 4 edge-adjacent kites on the [3.4.6.4] Laves lattice."""
    dq1, dr1 = HEX_DIRS[k]
    dq2, dr2 = HEX_DIRS[(k + 1) % 6]
    return (
        (q, r, (k - 1) % 6),
        (q, r, (k + 1) % 6),
        (q + dq1, r + dr1, (k + 2) % 6),
        (q + dq2, r + dr2, (k + 4) % 6),
    )


def precompute_orientation_templates():
    """Finds the exact 10 kite offsets (dq, dr, k) for all 12 Turtle orientations."""
    templates = {}
    for mir in (0, 1):
        for rot_deg in range(0, 360, 60):
            poly = [transform_pt(v, 0.0, 0.0, rot_deg, mir) for v in BASE_VERTS_DIM]
            kites = []
            for dq in range(-4, 5):
                for dr in range(-4, 5):
                    for k in range(6):
                        if point_in_poly(kite_centroid_dim(dq, dr, k), poly):
                            kites.append((dq, dr, k))
            assert len(kites) == 10, f"Expected 10 kites, got {len(kites)}"
            templates[(rot_deg, mir)] = tuple(kites)
    return templates


# =====================================================================
# BITMASK EXACT-COVER SOLVER (GUARANTEED ZERO GAPS & ZERO PINHOLES)
# =====================================================================
def solve_turtle_patch():
    t0 = time.time()
    templates = precompute_orientation_templates()

    # Convex padded pentagon (in mm) enclosing BOTH 2-tier and 3-tier 100mm trees
    # (including upper triangle ears!) with +6mm safety margin on every side.
    padded_hull_mm = [
        (-48.0, -6.0),
        ( 48.0, -6.0),
        ( 34.0, 60.0),
        (  0.0, 108.0),
        (-34.0, 60.0),
    ]

    # Build finite kite universe around the tree
    req_kites = []
    opt_kites = []
    grid_radius = int(math.ceil(115.0 / (3.0 * B_LEN))) + 5

    for q in range(-grid_radius, grid_radius + 1):
        for r in range(-grid_radius, grid_radius + 1):
            if abs(q + r) > grid_radius:
                continue
            for k in range(6):
                cx_dim, cy_dim = kite_centroid_dim(q, r, k)
                cx_mm = ORIGIN_X_MM + cx_dim * B_LEN
                cy_mm = ORIGIN_Y_MM + cy_dim * B_LEN
                if point_in_poly((cx_mm, cy_mm), padded_hull_mm):
                    req_kites.append((q, r, k))
                else:
                    opt_kites.append((q, r, k))

    all_kites = req_kites + opt_kites
    kite_to_id = {kt: idx for idx, kt in enumerate(all_kites)}
    num_req = len(req_kites)
    num_all = len(all_kites)

    # Identify outer-rim kites for fast BFS pinhole detection
    rim_ids = [
        kite_to_id[kt]
        for kt in opt_kites
        if max(abs(kt[0]), abs(kt[1]), abs(kt[0] + kt[1])) == grid_radius
    ]
    adj_ids = [
        tuple(kite_to_id[nb] for nb in kite_neighbors(*kt) if nb in kite_to_id)
        for kt in all_kites
    ]
    req_adj_req = [
        tuple(nb for nb in adj_ids[i] if nb < num_req)
        for i in range(num_req)
    ]

    # Enumerate all candidate placements covering at least 1 required kite.
    # Put mir == 0 BEFORE mir == 1 so lowest-bit extraction naturally prefers unflipped tiles!
    placements = []  # (q, r, rot_deg, mir, all_mask, req_set)
    for mir in (0, 1):
        for rot_deg in range(0, 360, 60):
            tmpl = templates[(rot_deg, mir)]
            for q in range(-grid_radius + 3, grid_radius - 2):
                for r in range(-grid_radius + 3, grid_radius - 2):
                    if abs(q + r) > grid_radius - 2:
                        continue
                    ids = []
                    valid = True
                    for dq, dr, k in tmpl:
                        kid = kite_to_id.get((q + dq, r + dr, k))
                        if kid is None:
                            valid = False
                            break
                        ids.append(kid)
                    if not valid:
                        continue
                    req_hit = frozenset(i for i in ids if i < num_req)
                    if not req_hit:
                        continue
                    all_mask = 0
                    for i in ids:
                        all_mask |= (1 << i)
                    placements.append((q, r, rot_deg, mir, all_mask, req_hit))

    num_p = len(placements)
    all_p_mask = (1 << num_p) - 1

    # Map each kite -> bitmask of placements covering it, and conflicts per placement
    kite_to_pmask = [0] * num_all
    for pid, (_, _, _, _, _, _) in enumerate(placements):
        am = placements[pid][4]
        tmp = am
        while tmp:
            lsb = tmp & -tmp
            kid = lsb.bit_length() - 1
            kite_to_pmask[kid] |= (1 << pid)
            tmp ^= lsb

    conflict_pmask = [0] * num_p
    for pid in range(num_p):
        am = placements[pid][4]
        cm = 0
        tmp = am
        while tmp:
            lsb = tmp & -tmp
            kid = lsb.bit_length() - 1
            cm |= kite_to_pmask[kid]
            tmp ^= lsb
        conflict_pmask[pid] = cm

    # Radial priority from center of tree
    req_dist = []
    for i in range(num_req):
        cx, cy = kite_centroid_dim(*req_kites[i])
        req_dist.append(math.hypot(cx, cy))

    def find_enclosed_pinholes(covered_all_mask):
        """Returns set of uncovered kite IDs trapped inside the placed patch."""
        visited = covered_all_mask
        queue = [rid for rid in rim_ids if not (visited & (1 << rid))]
        for rid in queue:
            visited |= (1 << rid)
        idx = 0
        while idx < len(queue):
            cur = queue[idx]
            idx += 1
            for nb in adj_ids[cur]:
                bit = 1 << nb
                if not (visited & bit):
                    visited |= bit
                    queue.append(nb)
        full_mask = (1 << num_all) - 1
        trapped_mask = full_mask ^ visited
        trapped = []
        while trapped_mask:
            lsb = trapped_mask & -trapped_mask
            trapped.append(lsb.bit_length() - 1)
            trapped_mask ^= lsb
        return trapped

    # Find central reflected seed placements to give the canonical focal cluster
    seed_pids = [
        pid for pid, (q, r, rot, mir, _, _) in enumerate(placements)
        if q == 0 and r == 0 and mir == 1
    ]

    rng = random.Random(42)
    for attempt in range(20):
        activity = [-0.01 * req_dist[i] + rng.uniform(0, 0.002) for i in range(num_req)]
        nodes = [0]
        max_nodes = 40000

        def backtrack(uncovered_req, covered_req_set, alive_p, covered_all_mask, chosen):
            nodes[0] += 1
            if nodes[0] > max_nodes:
                return None

            if not uncovered_req:
                # Verify zero trapped pinholes even in the outer overhanging skirt!
                trapped = find_enclosed_pinholes(covered_all_mask)
                if not trapped:
                    return chosen
                # Try filling trapped pocket if valid, otherwise backtrack
                t_kid = trapped[0]
                opts = kite_to_pmask[t_kid] & alive_p
                while opts:
                    lsb = opts & -opts
                    pid = lsb.bit_length() - 1
                    opts ^= lsb
                    res = backtrack(
                        uncovered_req,
                        covered_req_set,
                        alive_p & ~conflict_pmask[pid],
                        covered_all_mask | placements[pid][4],
                        chosen + [pid],
                    )
                    if res is not None:
                        return res
                return None

            # MRV + Wavefront adjacency + MiniSat-style conflict activity
            best_k = -1
            best_opts = 0
            best_key = (999999, 1, 999999.0)

            for k in uncovered_req:
                opts = kite_to_pmask[k] & alive_p
                if opts == 0:
                    activity[k] += 1.0
                    return None
                if (opts & (opts - 1)) == 0:
                    # Forced move (exactly 1 valid placement)! Take immediately.
                    best_k = k
                    best_opts = opts
                    break
                cnt = POPCOUNT(opts)
                touches = 0 if (not covered_req_set or any(nb in covered_req_set for nb in req_adj_req[k])) else 1
                key = (cnt, touches, -activity[k])
                if key < best_key:
                    best_key = key
                    best_k = k
                    best_opts = opts

            opts = best_opts
            while opts:
                lsb = opts & -opts
                pid = lsb.bit_length() - 1
                opts ^= lsb
                hit = placements[pid][5]
                res = backtrack(
                    uncovered_req - hit,
                    covered_req_set | hit,
                    alive_p & ~conflict_pmask[pid],
                    covered_all_mask | placements[pid][4],
                    chosen + [pid],
                )
                if res is not None:
                    return res

            activity[best_k] += 0.5
            return None

        init_uncovered = frozenset(range(num_req))
        if attempt < len(seed_pids):
            spid = seed_pids[attempt]
            hit = placements[spid][5]
            sol = backtrack(
                init_uncovered - hit,
                hit,
                all_p_mask & ~conflict_pmask[spid],
                placements[spid][4],
                [spid],
            )
        else:
            sol = backtrack(init_uncovered, frozenset(), all_p_mask, 0, [])

        if sol is not None:
            # Strict independent verification before returning!
            check_mask = 0
            for pid in sol:
                pm = placements[pid][4]
                assert (check_mask & pm) == 0, "Overlap detected!"
                check_mask |= pm
            req_full_mask = (1 << num_req) - 1
            assert (check_mask & req_full_mask) == req_full_mask, "Uncovered required kite!"
            assert len(find_enclosed_pinholes(check_mask)) == 0, "Enclosed pinhole detected!"

            dt = time.time() - t0
            n_mir = sum(1 for pid in sol if placements[pid][3] == 1)
            print(
                f"Solved & verified in {dt:.3f}s ({nodes[0]} search nodes): "
                f"{len(sol)} uniform Turtles ({n_mir} reflected), 0 gaps, 0 pinholes!"
            )
            poses_mm = []
            for pid in sol:
                q, r, rot_deg, mir, _, _ = placements[pid]
                hx_dim, hy_dim = hex_center_dim(q, r)
                tx_mm = ORIGIN_X_MM + hx_dim * B_LEN
                ty_mm = ORIGIN_Y_MM + hy_dim * B_LEN
                poses_mm.append((tx_mm, ty_mm, rot_deg, mir))
            return poses_mm

    raise RuntimeError("Failed to find tiling within retry budget.")


# =====================================================================
# WRITE COMPLETE OPENSCAD FILE
# =====================================================================
def write_openscad(poses_mm):
    verts_mm_str = ",\n    ".join(
        f"[{v[0] * B_LEN:.6f}, {v[1] * B_LEN:.6f}]" for v in BASE_VERTS_DIM
    )
    poses_str = ",\n    ".join(
        f"[{tx:.5f}, {ty:.5f}, {rot}, {mir}]" for tx, ty, rot, mir in poses_mm
    )

    scad_code = f"""// Auto-generated by generate_turtle_tree.py
// Verified 100% gap-free & pinhole-free uniform Turtle tiling ({len(poses_mm)} tiles)

/* [Ornament Layout & Render Mode] */
part_to_render = "Side-by-Side Print Plate"; // ["Side-by-Side Print Plate", "3D Assembled Preview", "Tree A (Bottom Slot)", "Tree B (Top Slot)", "Mesh Only (Debug)"]

// Number of golden-ratio equilateral triangle tiers (both 2 and 3 are 100% covered!)
num_tiers = {NUM_TIERS_DEFAULT}; // [2, 3]

// Total ornament height (mm)
total_height = {TOTAL_HEIGHT:.1f};

// Outer tree frame border width (mm)
frame_border = {FRAME_BORDER:.2f}; // [1.0:0.2:6.0]

keep_inner_triangle_bars = false;

/* [Print Thickness & Interlocking Slot] */
plate_thickness   = {PLATE_THICKNESS:.2f}; // [1.0:0.2:6.0]
slot_clearance    = 0.20; // [0.0:0.05:0.6]
slot_collar_wall  = 1.40; // [0.8:0.2:3.0]
full_height_spine = false;

/* [Stroke & Fine-Tuning] */
// Inside stroke width on each Turtle (shared interior walls = 2x this width)
stroke_thickness = {STROKE_THICKNESS:.2f}; // [0.3:0.05:3.0]

// Small nudge (+/- 5mm) if you want to shift the crop slightly inside the safety margin
nudge_x = 0.0; // [-5:0.5:5]
nudge_y = 0.0; // [-5:0.5:5]

$fn = 64;

// --- Golden-Ratio Centroid-Stacked Triangles ---
phi = (1 + sqrt(5)) / 2;

function extra_height_factor(n, i = 1) =
    (i >= n) ? 0 : (2 / 3) * pow(1 / phi, i) + extra_height_factor(n, i + 1);

h0 = total_height / (1 + extra_height_factor(num_tiers));
s0 = h0 * 2 / sqrt(3);

function tier_height(i) = h0 * pow(1 / phi, i);
function tier_side(i)   = s0 * pow(1 / phi, i);
function tier_y_base(i) =
    (i == 0) ? 0 :
    tier_y_base(i - 1) + tier_height(i - 1) - tier_height(i) / 3;

module single_tier_poly(i) {{
    yb = tier_y_base(i);
    s  = tier_side(i);
    h  = tier_height(i);
    polygon(points = [[-s / 2, yb], [s / 2, yb], [0, yb + h]]);
}}

module golden_tree_silhouette_2d() {{
    union() {{
        for (i = [0 : num_tiers - 1])
            single_tier_poly(i);
    }}
}}

module golden_tree_frame_2d() {{
    if (keep_inner_triangle_bars) {{
        for (i = [0 : num_tiers - 1]) {{
            difference() {{
                single_tier_poly(i);
                offset(delta = -frame_border) single_tier_poly(i);
            }}
        }}
    }} else {{
        difference() {{
            golden_tree_silhouette_2d();
            offset(delta = -frame_border) golden_tree_silhouette_2d();
        }}
    }}
}}

// --- Exact Precomputed Turtle Vertices (mm, scale = {TILE_SCALE}) ---
turtle_verts = [
    {verts_mm_str}
];

// --- Verified Gap-Free Turtle Poses: [tx_mm, ty_mm, rot_deg, mirror_x] ---
turtle_poses = [
    {poses_str}
];

module single_turtle_stroke_2d() {{
    difference() {{
        polygon(points = turtle_verts);
        offset(delta = -stroke_thickness)
            polygon(points = turtle_verts);
    }}
}}

module uniform_turtle_mesh_2d() {{
    translate([nudge_x, nudge_y])
        for (p = turtle_poses)
            translate([p[0], p[1]])
                rotate([0, 0, p[2]])
                    mirror([p[3] ? 1 : 0, 0, 0])
                        single_turtle_stroke_2d();
}}

// --- Combined Tree Half (Frame + Cropped Mesh + Cross-Lap Slot) ---
module tree_half_2d(slot_type = "bottom") {{
    slot_w = plate_thickness + slot_clearance;
    mid_y  = total_height * 0.50;

    slot_y_start = (slot_type == "bottom") ? -1.0 : mid_y;
    slot_h       = (slot_type == "bottom") ? (mid_y + 1.0) : (total_height - mid_y + 2.0);

    collar_y_start = full_height_spine ? 0 : slot_y_start;
    collar_h       = full_height_spine ? total_height : slot_h;

    difference() {{
        union() {{
            golden_tree_frame_2d();

            intersection() {{
                golden_tree_silhouette_2d();
                uniform_turtle_mesh_2d();
            }}

            intersection() {{
                golden_tree_silhouette_2d();
                translate([-(slot_w / 2 + slot_collar_wall), collar_y_start])
                    square([slot_w + 2 * slot_collar_wall, collar_h]);
            }}
        }}

        translate([-slot_w / 2, slot_y_start])
            square([slot_w, slot_h]);
    }}
}}

// --- Render Modes ---
if (part_to_render == "Mesh Only (Debug)") {{
    linear_extrude(height = plate_thickness, convexity = 25)
        uniform_turtle_mesh_2d();
    %translate([0, 0, plate_thickness])
        linear_extrude(height = 0.4)
            golden_tree_frame_2d();

}} else if (part_to_render == "Tree A (Bottom Slot)") {{
    linear_extrude(height = plate_thickness, convexity = 25)
        tree_half_2d("bottom");

}} else if (part_to_render == "Tree B (Top Slot)") {{
    linear_extrude(height = plate_thickness, convexity = 25)
        tree_half_2d("top");

}} else if (part_to_render == "Side-by-Side Print Plate") {{
    spacing = s0 * 0.58 + 6;
    translate([-spacing, 0, 0])
        linear_extrude(height = plate_thickness, convexity = 25)
            tree_half_2d("bottom");

    translate([spacing, 0, 0])
        linear_extrude(height = plate_thickness, convexity = 25)
            tree_half_2d("top");

}} else {{
    color("ForestGreen")
        rotate([90, 0, 0])
            translate([0, 0, -plate_thickness / 2])
                linear_extrude(height = plate_thickness, convexity = 25)
                    tree_half_2d("bottom");

    color("SeaGreen")
        rotate([90, 0, 90])
            translate([0, 0, -plate_thickness / 2])
                linear_extrude(height = plate_thickness, convexity = 25)
                    tree_half_2d("top");
}}
"""
    with open(OUTPUT_SCAD, "w", encoding="utf-8") as f:
        f.write(scad_code)
    print(f"Wrote OpenSCAD file -> {OUTPUT_SCAD}")


if __name__ == "__main__":
    poses = solve_turtle_patch()
    write_openscad(poses)