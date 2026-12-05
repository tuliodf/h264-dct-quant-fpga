library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity ram_sdp is
  generic (DEPTH     : positive := 4;
           WIDTH     : positive := 12;
           RAM_STYLE : string   := "M9K");
  port (
    clk   : in  std_logic;
    we    : in  std_logic;
    waddr : in  natural range 0 to DEPTH - 1;
    din   : in  signed(WIDTH - 1 downto 0);
    raddr : in  natural range 0 to DEPTH - 1;
    dout  : out signed(WIDTH - 1 downto 0)
  );
end entity;

architecture rtl of ram_sdp is
  type mem_t is array (0 to DEPTH - 1) of signed(WIDTH - 1 downto 0);
  signal mem : mem_t;
  attribute ramstyle : string;
  attribute ramstyle of mem : signal is RAM_STYLE;
begin
  process (clk)
  begin
    if rising_edge(clk) then
      if we = '1' then
        mem(waddr) <= din;
      end if;
      dout <= mem(raddr);
    end if;
  end process;
end architecture;
