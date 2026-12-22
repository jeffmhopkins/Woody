// Side section through the module at the panel's centre (x = panel.w / 2):
// the NE8FAV's axis, the toggle, J-LINK and the middle pot. Laid flat as
// (depth from the panel's front face, y): the player is on the left, the case
// on the right. Every depth is labelled from the value it is computed from,
// and the Intellijel Palette's limit is drawn both ways the manual can be read.
include <module.scad>
use <lib/annot.scad>
figure = true;
cut = "x2d";
vendor = false;
show_rails = true;
assembly();

yb = -power_drop - 6;          // the dimension lines' baseline, below everything
$k = 1.4;
module depth_dim(u0, u1, row, s) {
    dim([u0, yb - row * 6, 1], [u1, yb - row * 6, 1], s, [0, -2.2, 0], size = 1.9);
}
module mark(u, s, c = "Black", top = H + 6) {
    seg([u, yb, 1], [u, top, 1], r = 0.08, c = c);
    label([u + 0.8, top + 1.5, 1], s, size = 1.8, halign = "left", c = c);
}
depth_dim(0, T, 0, str("panel ", T));
depth_dim(T, T + jb_d, 1, str("jack body ", jb_d));
depth_dim(T + jb_d, T + jb_d + boards_t, 0, str(boards_t));
depth_dim(T + jb_d + boards_t, T + mb_d, 2, str("gap ", so_l));
depth_dim(T, T + mb_d, 3, str("NE8FAV setback ", mb_d));
depth_dim(T + mb_d + boards_t, T + depth_max_rear, 1, str("socket + ribbon ", depth_max_rear - mb_d - boards_t));
depth_dim(T, T + depth_max_rear, 4, str("deepest ", depth_max_rear, " behind the rear face"));
mark(T + case_depth_max, str("Palette ", case_depth_max, " (rear face)"), "Red");
mark(case_depth_max, str("...from the front face"), "OrangeRed", H + 12);
mark(-(knob_gap + knob_h), str("knob ", knob_gap + knob_h, " proud"), "DimGray", H + 18);
label([T + jb_d + boards_t / 2, H + 26, 1], "CV board", size = 2, halign = "center");
label([T + mb_d + boards_t / 2, H + 30, 1], "power board", size = 2, halign = "center");
label([T + 15, -power_drop - 1.5, 1], "ribbon to the bus board", size = 1.8, halign = "left");
label([20, H + 40, 1], str("SECTION AT x = ", cut_x(), " - depth from the panel's front face, mm"), size = 2.4, halign = "center");
// The deepest thing is off this plane: J-PWR-EURO and its socket, projected.
module ghost_rect(u0, u1, v0, v1, c) { color(c) translate([u0, v0, 0.5]) linear_extrude(0.05) difference() { square([u1 - u0, v1 - v0]); offset(delta = -0.3) square([u1 - u0, v1 - v0]); } }
ghost_rect(-mb_z0, -mb_z0 + power_h, pw[1] - power_l / 2, pw[1] + power_l / 2, "DimGray");
ghost_rect(-pw_seat, -pw_top, pw[1] - power_socket_l / 2, pw[1] + power_socket_l / 2, "Black");
label([-pw_top + 1, pw[1], 1], str("J-PWR-EURO + socket, at x = ", pw[0], " (projected)"), size = 1.6, halign = "left");
// U-ISO is off this plane too (its body ends left of it): projected, with its tails.
ghost_rect(-mb_z0, -mb_z0 + conv_body[2], conv_rect[1][1], conv_rect[2][1], "SteelBlue");
ghost_rect(-mb_z1 - conv_tail, -mb_z1, conv_rect[2][1] - 3.0, conv_rect[2][1] - 2.0, "SteelBlue");
ghost_rect(-mb_z1 - conv_tail, -mb_z1, conv_rect[1][1] + 2.0, conv_rect[1][1] + 3.0, "SteelBlue");
label([-mb_z0 + conv_body[2] + 1, conv_at[1] + 6, 1], str("U-ISO, at x = ", conv_at[0], " (projected)"), size = 1.6, halign = "left", c = "SteelBlue");
// SW-BW, on the CV board's rear face above the power board's top edge (projected).
ghost_rect(-jb_z0, -sw_z, sw_rect[1][1], sw_rect[2][1], "DarkOrange");
ghost_rect(-sw_z, -sw_z + sw_bw_knob[2], sw_bw_at[1] - sw_bw_knob[1] / 2, sw_bw_at[1] + sw_bw_knob[1] / 2, "DarkOrange");
label([-sw_z + sw_bw_knob[2] + 1, sw_bw_at[1], 1], str("SW-BW, at x = ", sw_bw_at[0], " (projected): the knob points back"), size = 1.6, halign = "left", c = "DarkOrange");
label([-mb_z0 + 1.5, pb_y1 + 1.5, 1], str("power board ends at y = ", pb_y1), size = 1.6, halign = "left");
