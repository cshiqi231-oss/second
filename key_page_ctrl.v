module key_page_ctrl #(
    parameter KEY_ACTIVE_LOW = 1'b1
)(
    input            clk,
    input            rst_n,
    input      [3:0] key,
    output reg [2:0] page_sel
);

localparam PAGE_UCAS   = 3'd0;
localparam PAGE_NAMES  = 3'd1;
localparam PAGE_IDS    = 3'd2;
localparam PAGE_COURSE = 3'd3;
localparam PAGE_CUSTOM = 3'd4;
localparam [3:0] KEY_IDLE = KEY_ACTIVE_LOW ? 4'b1111 : 4'b0000;

reg [3:0] key_sync0;
reg [3:0] key_sync1;
reg [3:0] key_last;
wire [3:0] key_pressed;
wire [3:0] key_rise;

assign key_pressed = KEY_ACTIVE_LOW ? ~key_sync1 : key_sync1;
assign key_rise = key_pressed & ~key_last;

always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        key_sync0 <= KEY_IDLE;
        key_sync1 <= KEY_IDLE;
        key_last  <= 4'b0000;
        page_sel  <= PAGE_UCAS;
    end else begin
        key_sync0 <= key;
        key_sync1 <= key_sync0;
        key_last  <= key_pressed;

        if (key_rise[0])
            page_sel <= PAGE_NAMES;
        else if (key_rise[1])
            page_sel <= PAGE_IDS;
        else if (key_rise[2])
            page_sel <= PAGE_COURSE;
        else if (key_rise[3])
            page_sel <= PAGE_CUSTOM;
    end
end

endmodule
