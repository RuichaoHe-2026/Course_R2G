// Diagnostic only: one driver and 65 macro inputs sharing a net, no parasitics.
module slew_minimal(input din, input clk, output [63:0] dout);
  wire shared;
  BUF_X1 driver (.A(din), .Z(shared));
  fakeram45_512x64 mem (
    .clk(clk), .we_in(shared), .w_mask_in({
      shared, shared, shared, shared, shared, shared, shared, shared,
      shared, shared, shared, shared, shared, shared, shared, shared,
      shared, shared, shared, shared, shared, shared, shared, shared,
      shared, shared, shared, shared, shared, shared, shared, shared,
      shared, shared, shared, shared, shared, shared, shared, shared,
      shared, shared, shared, shared, shared, shared, shared, shared,
      shared, shared, shared, shared, shared, shared, shared, shared,
      shared, shared, shared, shared, shared, shared, shared, shared}),
    .addr_in(9'b0), .wd_in(64'b0), .rd_out(dout)
  );
endmodule
