/*
    Parametric Arced Triangle with Bevel
    
    side_length : The distance between the 3 vertices of the triangle
    arc_radius  : The radius of the curved edges. 
                  (Note: Must be >= side_length / 2. If arc_radius == side_length, 
                  you get a perfect Reuleaux triangle).
    thickness   : Total Z-height of the extrusion.
    bevel       : The size of the 45-degree chamfer on the top face.
*/

module beveled_arced_triangle(side_length=40, arc_radius=40, thickness=10, bevel=2, $fn=120) {
    // Math validation: An arc connecting two points cannot have a radius 
    // smaller than half the distance between those points.
    r = max(arc_radius, side_length / 2);
    
    // Prevent bevel from exceeding total thickness
    b = min(bevel, thickness);
    
    // Calculate the distance from the origin to the center of each arc's circle
    // This perfectly places the intersection vertices at an equilateral triangle of `side_length`
    y_c = sqrt(r*r - pow(side_length/2, 2)) - (side_length / (2 * sqrt(3)));

    // A single cylindrical "tool" with a flat bottom and a chamfered top
    module beveled_tool() {
        // Flat extrusion portion
        cylinder(r=r, h=thickness - b);
        
        // Conical beveled top portion
        translate([0, 0, thickness - b])
            cylinder(r1=r, r2=max(0, r - b), h=b);
    }

    // Intersecting 3 of these tools rotated by 120 degrees creates 
    // the arced profile and perfectly wraps the bevel around the curved edges.
    intersection() {
        // Circle forming the bottom edge
        translate([0, y_c, 0]) 
            beveled_tool();

        // Circle forming the top-right edge
        rotate([0, 0, 120])
            translate([0, y_c, 0]) 
                beveled_tool();

        // Circle forming the top-left edge
        rotate([0, 0, 240])
            translate([0, y_c, 0]) 
                beveled_tool();
    }
}
union(){
    intersection(){
        translate([30, 15, 0])
            beveled_arced_triangle(
                side_length=57,
                arc_radius=150, 
                thickness=4,
                bevel=2);
        translate([3, -10, 0])
            cube([222, 75, 4]);
        }
        translate([3, -10, 0])
            cube([55.5, 10, 4]);
}
translate([55.5,0,0])
union(){
    intersection(){
        translate([30, 15, 0])
            beveled_arced_triangle(
                side_length=57,
                arc_radius=150, 
                thickness=4,
                bevel=2);
        translate([3, -10, 0])
            cube([222, 75, 4]);
        }
        translate([3, -10, 0])
            cube([55.5, 10, 4]);
}
translate([111,0,0])
union(){
    intersection(){
        translate([30, 15, 0])
            beveled_arced_triangle(
                side_length=57,
                arc_radius=150, 
                thickness=4,
                bevel=2);
        translate([3, -10, 0])
            cube([222, 75, 4]);
        }
        translate([3, -10, 0])
            cube([55.5, 10, 4]);
}
translate([166.5,0,0])
union(){
    intersection(){
        translate([30, 15, 0])
            beveled_arced_triangle(
                side_length=57,
                arc_radius=150, 
                thickness=4,
                bevel=2);
        translate([3, -10, 0])
            cube([222, 75, 4]);
        }
        translate([3, -10, 0])
            cube([55.5, 10, 4]);
}
/*
translate([85, 15, 0])
    beveled_arced_triangle(
        side_length=57,
        arc_radius=114, 
        thickness=4,
        bevel=2);
translate([140, 15, 0])
    beveled_arced_triangle(
        side_length=57,
        arc_radius=114, 
        thickness=4,
        bevel=2);
translate([195, 15, 0])
    beveled_arced_triangle(
        side_length=57,
        arc_radius=114, 
        thickness=4,
        bevel=2);*/
