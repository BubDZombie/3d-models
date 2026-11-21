// Spider-Man Homemade Suit Eyelid - Curved Arc Version
// All dimensions in millimeters

$fn = 120; // High resolution for smooth circles

// --- Main Dimensions ---
outer_diameter = 45.5;
thickness = 1.75;
rim_width = 1.5; // Width of the solid border around the mesh

// --- Eyelid Expression Controls ---

// 1. Arc Radii: Larger numbers create flatter/straighter lids.
top_arc_radius = 65;
bottom_arc_radius = 50;

// 2. Eye Opening: Distance from the center horizontal line to the edge of the lid.
// Smaller numbers create a tighter squint.
top_lid_opening = 11;  
bottom_lid_opening = 14;

// 3. Lid Angles: Tilt the lids for the squint expression.
// Negative value drops the inner brow for an angry/focused look
//top_lid_angle = -12;  
//bottom_lid_angle = 5; 
top_lid_angle = -10;  
bottom_lid_angle = 10;
module eyelid() {
    difference() {
        // 1. Base Disk
        cylinder(d=outer_diameter, h=thickness, center=true);

        // 2. The Eye Aperture (Mesh viewing area)
        // We define the viewing hole by intersecting three circles, 
        // then subtract that hole from the solid base disk.
        intersection() {
            // Maximum opening size inside the rim
            cylinder(d=outer_diameter - (rim_width * 2), h=thickness + 2, center=true);
            
            // Top Eyelid Arc Area (Keeps area below the curve)
            rotate([0, 0, top_lid_angle])
                translate([0, -top_arc_radius + top_lid_opening, 0])
                cylinder(r=top_arc_radius, h=thickness + 4, center=true);
                
            // Bottom Eyelid Arc Area (Keeps area above the curve)
            rotate([0, 0, bottom_lid_angle])
                translate([0, bottom_arc_radius - bottom_lid_opening, 0])
                cylinder(r=bottom_arc_radius, h=thickness + 4, center=true);
        }
    }
}

// Render the part
eyelid();