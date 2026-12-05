library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity codec4x4 is
  port (
    clk, rst       : in  std_logic;
    qp             : in  unsigned(5 downto 0);
    in_valid       : in  std_logic;
    in_ready       : out std_logic;
    p0, p1, p2, p3 : in  unsigned(7 downto 0);
    z_valid        : out std_logic;
    z_row          : out unsigned(1 downto 0);
    z0, z1, z2, z3 : out signed(11 downto 0);
    out_valid      : out std_logic;
    out_col        : out unsigned(1 downto 0);
    o0, o1, o2, o3 : out unsigned(7 downto 0)
  );
end entity;

architecture rtl of codec4x4 is
  signal x0, x1, x2, x3 : signed(8 downto 0);
  signal y_valid        : std_logic;
  signal y_row          : unsigned(1 downto 0);
  signal y0, y1, y2, y3 : signed(14 downto 0);
  signal q_valid        : std_logic;
  signal q_row          : unsigned(1 downto 0);
  signal q0, q1, q2, q3 : signed(11 downto 0);
  signal w_valid        : std_logic;
  signal w_row          : unsigned(1 downto 0);
  signal w0, w1, w2, w3 : signed(15 downto 0);
  signal i_ready        : std_logic;
  signal r_valid        : std_logic;
  signal r_col          : unsigned(1 downto 0);
  signal r0, r1, r2, r3 : signed(13 downto 0);

  function pixel(r : signed(13 downto 0)) return unsigned is
    variable s : signed(14 downto 0);
  begin
    s := resize(r, 15) + 128;
    if s < 0 then
      return to_unsigned(0, 8);
    elsif s > 255 then
      return to_unsigned(255, 8);
    else
      return unsigned(s(7 downto 0));
    end if;
  end function;
begin
  x0 <= signed(resize(p0, 9)) - 128;
  x1 <= signed(resize(p1, 9)) - 128;
  x2 <= signed(resize(p2, 9)) - 128;
  x3 <= signed(resize(p3, 9)) - 128;

  u_dct : entity work.dct4x4
    generic map (W_IN => 9)
    port map (clk, rst, in_valid, in_ready, x0, x1, x2, x3,
              y_valid, y_row, y0, y1, y2, y3);

  u_q : entity work.quant4
    port map (clk, rst, qp, y_valid, y_row, y0, y1, y2, y3,
              q_valid, q_row, q0, q1, q2, q3);

  u_dq : entity work.dequant4
    port map (clk, rst, qp, q_valid, q_row, q0, q1, q2, q3,
              w_valid, w_row, w0, w1, w2, w3);

  u_idct : entity work.idct4x4
    generic map (W_IN => 16, W_OUT => 14)
    port map (clk, rst, w_valid, i_ready, w0, w1, w2, w3,
              r_valid, r_col, r0, r1, r2, r3);

  process (clk)
  begin
    if rising_edge(clk) then
      assert rst = '1' or w_valid /= '1' or i_ready = '1'
        report "codec4x4: idct4x4 recusou uma linha (dado perdido)" severity failure;
    end if;
  end process;

  z_valid <= q_valid;
  z_row   <= q_row;
  z0 <= q0; z1 <= q1; z2 <= q2; z3 <= q3;

  process (clk)
  begin
    if rising_edge(clk) then
      if rst = '1' then
        out_valid <= '0';
      else
        out_valid <= r_valid;
        if r_valid = '1' then
          o0 <= pixel(r0); o1 <= pixel(r1); o2 <= pixel(r2); o3 <= pixel(r3);
          out_col <= r_col;
        end if;
      end if;
    end if;
  end process;
end architecture;
