use <../mesh/mesh.scad>

OUTER_DIAMETER = 45.5;
THICKNESS      = 2;
MESH_SPACING   = 3.5;
MESH_SIZE      = 1;
RIM_WIDTH      = MESH_SIZE;   // solid ring width, same as a strut

module lens() {
    rim_inner_d = OUTER_DIAMETER - 2 * RIM_WIDTH;

    union() {
        // Solid rim
        difference() {
            cylinder(d = OUTER_DIAMETER, h = THICKNESS, $fn = 128);
            translate([0, 0, -0.1])
                cylinder(d = rim_inner_d, h = THICKNESS + 0.2, $fn = 128);
        }

        // Mesh, clipped to the inner circle of the rim
        intersection() {
            cylinder(d = rim_inner_d, h = THICKNESS, $fn = 128);
            translate([-OUTER_DIAMETER/2, -OUTER_DIAMETER/2, 0])
                gen_mesh(
                    total_x       = OUTER_DIAMETER,
                    total_y       = OUTER_DIAMETER,
                    total_z       = THICKNESS,
                    mesh_spacing  = MESH_SPACING,
                    mesh_size     = MESH_SIZE
                );
        }
    }
}

lens();