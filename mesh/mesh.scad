module gen_mesh(total_x, total_y, total_z, mesh_spacing, mesh_size) {
    x_count = floor(total_x / mesh_spacing);
    x_step = (total_x - mesh_size) / x_count;
    y_count = floor(total_y / mesh_spacing);
    y_step = (total_y - mesh_size) / y_count;

    // Struts running in the Y direction
    for (x_index = [0 : x_count]) {
        translate([(x_index * x_step) + (mesh_size / 2), total_y/2, total_z / 2])
            cube([mesh_size, total_y, total_z], true);
    }

    // Struts running in the X direction
    for (y_index = [0 : y_count]) {
        translate([total_x/2, (y_index * y_step) + (mesh_size / 2), total_z / 2])
            cube([total_x, mesh_size, total_z], true);
    }
}

// Example call
gen_mesh(
    total_x = 22.5,
    total_y = 22.5,
    total_z = 2,
    mesh_spacing = 1.5,
    mesh_size = 0.4
);