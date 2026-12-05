library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity transp_ram is
  generic (W : positive := 12);
  port (
    clk, rst       : in  std_logic;
    in_valid       : in  std_logic;
    in_ready       : out std_logic;
    r0, r1, r2, r3 : in  signed(W - 1 downto 0);
    out_valid      : out std_logic;
    out_idx        : out unsigned(1 downto 0);
    c0, c1, c2, c3 : out signed(W - 1 downto 0)
  );
end entity;

architecture rtl of transp_ram is
  type vec4_t  is array (0 to 3) of signed(W - 1 downto 0);
  type bank4_t is array (0 to 1) of vec4_t;
  type addr4_t is array (0 to 3) of natural range 0 to 3;

  signal escreve, le   : std_logic;
  signal wbank, rbank  : natural range 0 to 1;
  signal wrow, rcol    : unsigned(1 downto 0);
  signal linha, din    : vec4_t;
  signal ra            : addr4_t;
  signal waddr         : natural range 0 to 3;
  signal dout          : bank4_t;
  signal rbank_q       : natural range 0 to 1 := 0;
  signal idx_q         : unsigned(1 downto 0) := "00";
begin
  u_fsm : entity work.pingpong_fsm
    port map (clk, rst, in_valid, in_ready, escreve, wbank, wrow, le, rbank, rcol);

  linha <= (r0, r1, r2, r3);
  waddr <= to_integer(wrow);

  g_end : for m in 0 to 3 generate
    din(m) <= linha(to_integer(to_unsigned(m, 2) - wrow));
    ra(m)  <= to_integer(to_unsigned(m, 2) - rcol);
  end generate;

  g_banco : for b in 0 to 1 generate
    g_ram : for m in 0 to 3 generate
      signal we_bm : std_logic;
    begin
      we_bm <= escreve when wbank = b else '0';
      u_ram : entity work.ram_sdp
        generic map (DEPTH => 4, WIDTH => W)
        port map (clk, we_bm, waddr, din(m), ra(m), dout(b)(m));
    end generate;
  end generate;

  process (clk)
  begin
    if rising_edge(clk) then
      if rst = '1' then
        out_valid <= '0';
      else
        out_valid <= le;
        if le = '1' then
          rbank_q <= rbank;
          idx_q   <= rcol;
        end if;
      end if;
    end if;
  end process;

  out_idx <= idx_q;
  c0 <= dout(rbank_q)(to_integer(to_unsigned(0, 2) + idx_q));
  c1 <= dout(rbank_q)(to_integer(to_unsigned(1, 2) + idx_q));
  c2 <= dout(rbank_q)(to_integer(to_unsigned(2, 2) + idx_q));
  c3 <= dout(rbank_q)(to_integer(to_unsigned(3, 2) + idx_q));
end architecture;
