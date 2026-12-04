// Hazard3-Doom functional model of the SoC's 8-bit GPIO_OUT register.
using Antmicro.Renode.Core;
using Antmicro.Renode.Logging;
using Antmicro.Renode.Peripherals.Bus;

namespace Antmicro.Renode.Peripherals.GPIOPort
{
    public class Hazard3DoomGpio : BaseGPIOPort, IDoubleWordPeripheral, IKnownSize
    {
        public Hazard3DoomGpio(IMachine machine) : base(machine, 8)
        {
        }

        public long Size => 0x1000;

        public uint ReadDoubleWord(long offset)
        {
            if(offset == 0)
            {
                return output;
            }
            this.Log(LogLevel.Warning, "Unmodeled GPIO read at offset 0x{0:X}", offset);
            return 0;
        }

        public void WriteDoubleWord(long offset, uint value)
        {
            if(offset != 0)
            {
                this.Log(LogLevel.Warning, "Unmodeled GPIO write at offset 0x{0:X}", offset);
                return;
            }
            output = value & 0xffu;
            for(var i = 0; i < 8; ++i)
            {
                Connections[i].Set((output & (1u << i)) != 0);
            }
        }

        public override void Reset()
        {
            output = 0;
            base.Reset();
        }

        private uint output;
    }
}
