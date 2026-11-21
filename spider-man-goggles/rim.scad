// Spider-Man Homemade Suit - Lens Rim (Flat Greebles & Chamfers)
// All dimensions in millimeters

$fn = 120; // High resolution for smooth cylinders

// --- Main Dimensions ---
chamfer_size = 1; // Size of the top outer edge chamfer

// Lower Wall (Base of the rim)
lower_id = 45.75;
lower_od = 55.0;
lower_h = 11;

// Upper Wall (Stepped section)
upper_id = 41.0;
upper_od = 53;
upper_h = 2;

// --- Greeble Settings ---
greeble_count = 16;
greeble_width = 3.5;   // Overall width along the perimeter
greeble_height = 8;    // Overall height 
greeble_depth = 1;     // Outward protrusion

module flat_greeble(w, h, d) {
    // Uses hull to create a truncated pyramid with a flat face.
    // To guarantee 45-degree chamfers on all sides for safe printing,
    // the outer flat face dimensions are reduced by 2 * depth.
    
    flat_w = max(0.1, w - (d * 2));
    flat_h = max(0.1, h - (d * 2));
    
    hull() {
        // Base embedded slightly into the cylinder wall
        translate([0, -0.5, 0])
            cube([w, 1, h], center=true);
            
        // Flat outer face
        translate([0, d, 0])
            cube([flat_w, 0.1, flat_h], center=true);
    }
}

module chamfered_tube(od, id, h, c) {
    // Creates a hollow tube with a chamfer on the top outer edge
    difference() {
        union() {
            // Main straight body
            cylinder(d=od, h=h - c, center=false);
            // Top chamfer (angles inward)
            translate([0, 0, h - c])
                cylinder(d1=od, d2=od - (c * 2), h=c, center=false);
        }
        // Hollow center
        translate([0, 0, -1])
            cylinder(d=id, h=h + 2, center=false);
    }
}

module rim() {
    union() {
        // 1. Lower Wall (with chamfer)
        chamfered_tube(lower_od, lower_id, lower_h, chamfer_size);
        
        // 2. Upper Wall (Stepped up, with chamfer)
        translate([0, 0, lower_h])
            chamfered_tube(upper_od, upper_id, upper_h, chamfer_size);
            
        // 3. Perimeter Greebles
        // Placed along the lower wall
        for(i = [0 : greeble_count - 1]) {
            rotate([0, 0, i * (360 / greeble_count)])
                translate([0, lower_od / 2, (lower_h - chamfer_size) / 2])
                    flat_greeble(greeble_width, greeble_height, greeble_depth);
        }
    }
}

// Render the part
rim();