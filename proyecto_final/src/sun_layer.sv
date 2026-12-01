// Author: Roman (romanmg00).
// Synthwave sun layer: circle centred at (640, 432) with radius 160,
// horizontal stripes in the bottom half, and a yellow-to-pink row gradient.
module sun_layer (
    input  logic        clk,
    input  logic [10:0] curr_x, curr_y,
    output logic        sun,        // pixel inside the sun and not in a stripe
    output logic [11:0] sun_color
);
    localparam logic signed [11:0] CX       = 12'sd640;
    localparam logic signed [11:0] CY       = 12'sd432;
    localparam logic signed [23:0] R2       = 24'sd25600;  // 160^2
    localparam logic        [18:0] DX2_INIT = 19'd409600;  // (-640)^2

    // 1. Combinational: signed offsets, x step, y range, stripes and the row's T
    logic signed [11:0] dx, dy;
    logic signed [12:0] dx_step;
    logic               in_y;
    logic               stripe_row;
    logic        [3:0]  sun_band;
    logic signed [23:0] dy2, t_next;

    assign dx         = $signed({1'b0, curr_x}) - CX;
    assign dy         = $signed({1'b0, curr_y}) - CY;
    assign dx_step    = $signed({dx, 1'b0}) + 13'sd1;         // 2*dx + 1 (-1279..1279)

    assign in_y       = (curr_y >= 11'd272) && (curr_y <= 11'd592);
    assign stripe_row = (dy >= 12'sd0) && (dy[3:0] < dy[7:4]);
    assign sun_band   = 4'((curr_y - 11'd272) >> 5);          // 0..10 inside the sun
    assign dy2        = 24'(dy) * 24'(dy);
    assign t_next     = R2 - dy2;

    // 2. Registers: dx2 per pixel; T, sun_on and sun_color per row (1 cycle ahead)
    logic        [18:0] dx2    = DX2_INIT;
    logic signed [23:0] T      = 24'sd0;
    logic               sun_on = 1'b0;

    always_ff @(posedge clk) begin
        if (curr_x >= 11'd1280) begin
            dx2 <= DX2_INIT;
        end else begin
            // Sign-extend dx_step to 19 bits so the sum wraps cleanly mod 2^19
            dx2 <= dx2 + {{6{dx_step[12]}}, dx_step};
        end

        T         <= t_next;
        sun_on    <= in_y && !stripe_row;
        sun_color <= {4'hF, 4'hF - sun_band, sun_band};
    end

    // 3. Output: both operands as 24-bit signed (dx2 is never negative)
    assign sun = sun_on && ($signed({5'b0, dx2}) <= T);

endmodule
