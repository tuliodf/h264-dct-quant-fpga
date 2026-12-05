library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity dct4x4 is
  generic (W_IN : positive := 9);
  port (
    clk, rst       : in  std_logic;
    in_valid       : in  std_logic;
    in_ready       : out std_logic;
    x0, x1, x2, x3 : in  signed(W_IN - 1 downto 0);
    out_valid      : out std_logic;
    out_col        : out unsigned(1 downto 0);
    y0, y1, y2, y3 : out signed(W_IN + 5 downto 0)
  );
end entity;

architecture rtl of dct4x4 is
  constant WM : positive := W_IN + 3;
  signal r0, r1, r2, r3 : signed(WM - 1 downto 0);
  signal c0, c1, c2, c3 : signed(WM - 1 downto 0);
begin
  u_row : entity work.dct4_1d
    generic map (W_IN => W_IN)
    port map (x0, x1, x2, x3, r0, r1, r2, r3);

  u_mem : entity work.transp_ram
    generic map (W => WM)
    port map (clk, rst, in_valid, in_ready, r0, r1, r2, r3,
              out_valid, out_col, c0, c1, c2, c3);

  u_col : entity work.dct4_1d
    generic map (W_IN => WM)
    port map (c0, c1, c2, c3, y0, y1, y2, y3);
end architecture;
