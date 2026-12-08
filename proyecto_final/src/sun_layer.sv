// Author: Roman (romanmg00).
// Synthwave sun layer: reads {lit, hw[7:0], color[11:0]} per row from sun_rows_roman.mem.
module sun_layer (
    input  logic        clk,
    input  logic [10:0] curr_x, curr_y,
    output logic        sun,        // pixel inside the sun and not in a stripe
    output logic [11:0] sun_color
);
    logic [20:0] sun_rom [0:320];
    initial $readmemh("sun_rows_roman.mem", sun_rom);

    logic        in_y;
    logic [8:0]  sun_addr;
    logic [20:0] sun_word;
    logic        sun_lit;
    logic [7:0]  sun_hw;
    logic [11:0] sun_col;

    assign in_y     = (curr_y >= 11'd272) && (curr_y <= 11'd592);
    assign sun_addr = in_y ? 9'(curr_y - 11'd272) : 9'd0;
    assign sun_word = sun_rom[sun_addr];
    assign sun_lit  = sun_word[20];
    assign sun_hw   = sun_word[19:12];
    assign sun_col  = sun_word[11:0];

    logic        sun_on    = 1'b0;
    logic [10:0] sun_left  = 11'd0;
    logic [10:0] sun_right = 11'd0;

    always_ff @(posedge clk) begin
        sun_on    <= in_y && sun_lit;
        sun_left  <= 11'd640 - {3'b0, sun_hw};
        sun_right <= 11'd640 + {3'b0, sun_hw};
        sun_color <= sun_col;
    end

    assign sun = sun_on && (curr_x >= sun_left) && (curr_x <= sun_right);

endmodule
