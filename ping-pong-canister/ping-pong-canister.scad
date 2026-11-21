// 3-Ball Table Tennis Canister (CF-PLA Optimized)
// Prints without supports. Twist-lock bayonet mechanism.

$fn = 120; // High resolution for smooth curves

// --- Core Dimensions ---
ball_d = 40.0;
ball_count = 3;
clearance = 1.0; // Clearance for balls to drop in easily

wall = 2.5; // Strong walls for CF-PLA
inner_r = (ball_d + clearance) / 2;     // 20.5 mm
canister_r = inner_r + wall;            // 23.0 mm
canister_h = (ball_d * ball_count) + 5; // 125.0 mm

// --- Twist Lock Parameters ---
lid_tol = 0.4; // Radial tolerance for stiff filaments
lid_inner_r = canister_r + lid_tol; 
lid_wall = 2.0;

peg_size = 3.0;     // Size of the canister diamond pegs
groove_size = 4.2;  // Size of the lid track (oversized for easy twisting)

// Calculate lid outer radius to safely contain the deep locking grooves
lid_outer_r = lid_inner_r + (groove_size * 0.707) + lid_wall; 
lid_h = 18.0;

// Z-height of the locking pegs on the canister
peg_z = canister_h - 7.5;

// --- Helper Modules ---

// A cube rotated 45 degrees to create a support-free diamond profile
module diamond_peg(size) {
    rotate([0, 45, 0]) cube([size, size, size], center=true);
}

// --- Main Parts ---

module canister() {
    difference() {
        union() {
            // Main cylindrical body
            cylinder(r=canister_r, h=canister_h);
            
            // 3 Bayonet locking pegs
            for(i = [0, 120, 240]) {
                rotate([0, 0, i])
                translate([canister_r, 0, peg_z])
                diamond_peg(peg_size);
            }
        }
        
        // Hollow interior
        translate([0, 0, wall])
        cylinder(r=inner_r, h=canister_h + 1);

        // Inner lip chamfer (makes loading balls easier)
        translate([0, 0, canister_h - 1])
        cylinder(r1=inner_r, r2=inner_r + 1, h=1.05);
        
        // Base elephant-foot compensation chamfer
        translate([0, 0, -0.01])
        difference() {
            cylinder(r=canister_r + 2, h=1.5);
            cylinder(r1=canister_r - 1.5, r2=canister_r + 0.5, h=1.5);
        }
    }
}

module lid() {
    // Defines the bayonet groove path in the Lid's top-down print orientation
    pts = [
        [0, lid_h + 1],           // P1: Entry cut (open at the lip)
        [0, lid_wall + 7],        // P2: Vertical drop
        [-30, lid_wall + 5.8],    // P3: Twist cam (pulls lid down tightly against canister)
        [-35, lid_wall + 6.1]     // P4: Locking detent (snaps it into place)
    ];

    difference() {
        union() {
            // Main lid body
            cylinder(r=lid_outer_r, h=lid_h);
            
            // External knurled grips
            for(i = [0 : 10 : 359]) {
                rotate([0, 0, i])
                translate([lid_outer_r, 0, 0])
                cylinder(r=1.5, h=lid_h);
            }
        }

        // Inner cavity
        translate([0, 0, lid_wall])
        cylinder(r=lid_inner_r, h=lid_h + 1);

        // --- NEW: 45-Degree Chamfer at the Bottom (Base of the print) ---
        // Tapers the knurls and lid base smoothly at 45 degrees
        translate([0, 0, -0.01])
        difference() {
            cylinder(r=lid_outer_r + 5, h=2.5);
            cylinder(r1=lid_outer_r - 1.0, r2=lid_outer_r + 1.5, h=2.5);
        }

        // --- NEW: 45-Degree Chamfer at the Top (Open rim of the print) ---
        // Tapers the ends of the knurls so there is no 90-degree overhang
        translate([0, 0, lid_h - 2.49])
        difference() {
            cylinder(r=lid_outer_r + 5, h=2.5);
            cylinder(r1=lid_outer_r + 1.5, r2=lid_outer_r - 1.0, h=2.5);
        }

        // Inner lip chamfer (helps guide the lid onto the canister)
        translate([0, 0, lid_h - 1])
        cylinder(r1=lid_inner_r, r2=lid_inner_r + 1.5, h=1.05);

        // Internal bayonet locking grooves
        for(rot = [0, 120, 240]) {
            rotate([0, 0, rot]) {
                for(i = [0 : len(pts) - 2]) {
                    hull() {
                        rotate([0, 0, pts[i][0]])
                        translate([lid_inner_r, 0, pts[i][1]])
                        diamond_peg(groove_size);

                        rotate([0, 0, pts[i+1][0]])
                        translate([lid_inner_r, 0, pts[i+1][1]])
                        diamond_peg(groove_size);
                    }
                }
            }
        }
    }
}

// --- Render Layout ---
translate([canister_r + 5, 0, 0]) canister();
//translate([-lid_outer_r - 5, 0, 0]) lid();
/*canister();
rotate([180,0,0])
  translate([0,0,-canister_h])
  lid();
*/