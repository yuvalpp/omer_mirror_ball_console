// Omer single-fixture DMX console for NanoESP32_XY017_DMX_Test v2.
using System;
using System.Drawing;
using System.IO.Ports;
using System.Windows.Forms;

internal sealed class DmxConsole : Form {
    static readonly Color Bg=Color.FromArgb(16,23,33), Card=Color.FromArgb(27,37,51),
        Ink=Color.FromArgb(235,241,248), Muted=Color.FromArgb(159,175,195),
        Accent=Color.FromArgb(65,213,186), Border=Color.FromArgb(54,70,90);
    static readonly string[] ColorNames={"Red","Green","Blue","White"};
    static readonly Color[] Colors={Color.FromArgb(244,100,107),Color.FromArgb(79,209,139),Color.FromArgb(89,157,255),Color.WhiteSmoke};
    readonly ComboBox ports=new ComboBox();
    readonly NumericUpDown address=new NumericUpDown();
    readonly Button connect=new Button(), refresh=new Button(), blackout=new Button();
    readonly Button[] presets=new Button[4];
    readonly TrackBar[] sliders=new TrackBar[4];
    readonly Label[] channelLabels=new Label[4], valueLabels=new Label[4];
    readonly int[] target=new int[4];
    readonly Label status, detail, mode, fx, confirmed;
    readonly TextBox log=new TextBox();
    readonly Timer tick=new Timer();
    SerialPort serial;
    bool ready, dirty, updating;
    string buffer="", flight=null;
    DateTime deadline, lastSend;

    [STAThread] static void Main() {
        Application.EnableVisualStyles(); Application.SetCompatibleTextRenderingDefault(false);
        Application.Run(new DmxConsole());
    }
    static Label L(Control p,string t,int x,int y,int w,int h,float size,Color c,bool bold=false) {
        var l=new Label{Text=t,ForeColor=c,AutoEllipsis=true,BackColor=Color.Transparent,
            Font=new Font("Segoe UI",size,bold?FontStyle.Bold:FontStyle.Regular),TextAlign=ContentAlignment.MiddleLeft};
        l.SetBounds(x,y,w,h);p.Controls.Add(l);return l;
    }
    static Panel P(Control parent,int x,int y,int w,int h){
        var p=new Panel{BackColor=Card};p.SetBounds(x,y,w,h);parent.Controls.Add(p);return p;
    }
    static void B(Control p,Button b,string t,int x,int y,int w,int h,Color c,Color fg){
        b.Text=t;b.SetBounds(x,y,w,h);b.FlatStyle=FlatStyle.Flat;b.FlatAppearance.BorderSize=0;
        b.BackColor=c;b.ForeColor=fg;b.UseVisualStyleBackColor=false;b.Cursor=Cursors.Hand;
        b.Font=new Font("Segoe UI",10,FontStyle.Bold);p.Controls.Add(b);
    }
    DmxConsole(){
        Text="Omer | RGBW Spotlight Console";BackColor=Bg;ForeColor=Ink;Font=new Font("Segoe UI",10);
        ClientSize=new Size(850,592);AutoScaleMode=AutoScaleMode.Font;FormBorderStyle=FormBorderStyle.FixedSingle;
        MaximizeBox=false;StartPosition=FormStartPosition.CenterScreen;
        L(this,"OMER  /  LIGHT CONTROL",24,12,500,20,10,Accent,true);
        L(this,"RGBW Spotlight Console",24,32,625,43,24,Ink,true);
        L(this,"Nano ESP32  •  XY-017  •  6-channel fixture",25,77,620,22,11,Muted);
        B(this,blackout,"ALL OFF",674,34,152,48,Color.FromArgb(150,45,57),Color.White);
        blackout.Click+=(s,e)=>Preset(-1);

        var bar=P(this,24,110,802,87);
        L(bar,"SERIAL PORT",14,8,115,20,9,Muted,true);
        ports.DropDownStyle=ComboBoxStyle.DropDownList;ports.FlatStyle=FlatStyle.Flat;ports.BackColor=Border;ports.ForeColor=Ink;
        ports.SetBounds(14,34,104,30);bar.Controls.Add(ports);
        B(bar,refresh,"Refresh",126,34,75,31,Border,Ink);refresh.Click+=(s,e)=>RefreshPorts();
        B(bar,connect,"Connect",209,34,105,31,Accent,Bg);
        connect.Click+=(s,e)=>{if(serial==null)Open();else ClosePort("Disconnected","Last DMX output may remain active.");};
        L(bar,"DMX address",328,8,112,20,9,Muted,true);
        address.Minimum=1;address.Maximum=507;address.Value=1;address.BackColor=Border;address.ForeColor=Ink;
        address.SetBounds(328,34,96,29);bar.Controls.Add(address);address.ValueChanged+=(s,e)=>UpdateLabels();
        status=L(bar,"Disconnected",448,9,345,30,14,Muted,true);
        detail=L(bar,"Close Arduino Serial Monitor first.",448,39,345,30,10,Muted);

        mode=L(this,"CH 1   Manual = 255",24,208,260,31,11,Accent,true);
        fx=L(this,"CH 6   FX = 0 (steady)",330,208,285,31,11,Accent,true);
        L(this,"0 - 255",728,208,98,31,10,Muted);
        for(int i=0;i<4;i++){
            int n=i;var p=P(this,24+(i%2)*411,246+(i/2)*93,391,83);
            var swatch=new Panel{BackColor=Colors[i]};swatch.SetBounds(12,13,7,23);p.Controls.Add(swatch);
            channelLabels[i]=L(p,ColorNames[i],28,8,240,29,12,Ink,true);
            valueLabels[i]=L(p,"-",300,7,77,28,17,Colors[i],true);valueLabels[i].TextAlign=ContentAlignment.MiddleRight;
            sliders[i]=new TrackBar{Minimum=0,Maximum=255,TickStyle=TickStyle.None,SmallChange=1,LargeChange=16,AutoSize=false,BackColor=Card,Cursor=Cursors.Hand};
            sliders[i].SetBounds(14,39,362,35);p.Controls.Add(sliders[i]);
            sliders[i].Scroll+=(s,e)=>{if(ready&&!updating){target[n]=sliders[n].Value;Queue();}};
        }
        L(this,"SOLID COLOR TEST",24,438,200,24,10,Muted,true);
        for(int i=0;i<4;i++){
            int n=i;presets[i]=new Button();B(this,presets[i],ColorNames[i],24+i*109,467,99,37,Colors[i],Bg);
            presets[i].Click+=(s,e)=>Preset(n);
        }
        confirmed=L(this,"Waiting for connection",470,463,356,45,11,Muted,true);
        L(this,"DEVICE RESPONSES",24,515,300,21,9,Muted,true);
        log.SetBounds(24,539,802,43);log.Multiline=true;log.ScrollBars=ScrollBars.Vertical;
        log.ReadOnly=true;log.BorderStyle=BorderStyle.None;log.BackColor=Card;log.ForeColor=Muted;log.Font=new Font("Consolas",9);
        Controls.Add(log);tick.Interval=50;tick.Tick+=(s,e)=>Poll();tick.Start();
        FormClosing+=(s,e)=>{tick.Stop();ClosePort("Disconnected","");};
        RefreshPorts();UpdateLabels();SetState(false,"Disconnected","Close Arduino Serial Monitor first.");
    }
    void UpdateLabels(){
        int a=(int)address.Value;
        mode.Text="CH "+a+"   Manual = 255";
        fx.Text="CH "+(a+5)+"   FX = 0 (steady)";
        for(int i=0;i<4;i++)channelLabels[i].Text=ColorNames[i]+"   /   CH "+(a+i+1);
    }
    void RefreshPorts(){
        string old=ports.Text;ports.Items.Clear();string[] list=SerialPort.GetPortNames();Array.Sort(list);ports.Items.AddRange(list);
        if(ports.Items.Contains(old))ports.SelectedItem=old;else if(ports.Items.Contains("COM3"))ports.SelectedItem="COM3";else if(list.Length>0)ports.SelectedIndex=0;
        connect.Enabled=serial!=null||ports.Items.Count>0;
    }
    void SetState(bool ok,string stat,string description){
        ready=ok;status.Text=stat;status.ForeColor=ok?Accent:Muted;detail.Text=description;
        connect.Text=serial==null?"Connect":"Disconnect";connect.BackColor=serial==null?Accent:Border;connect.ForeColor=serial==null?Bg:Ink;
        ports.Enabled=address.Enabled=refresh.Enabled=serial==null;connect.Enabled=serial!=null||ports.Items.Count>0;
        blackout.Enabled=ready;for(int i=0;i<4;i++){sliders[i].Enabled=ready;presets[i].Enabled=ready;}
        if(!ok){confirmed.Text="Not confirmed";confirmed.ForeColor=Muted;for(int i=0;i<4;i++)valueLabels[i].Text="-";}
    }
    void Log(string s){if(log.TextLength>12000)log.Clear();log.AppendText(DateTime.Now.ToString("HH:mm:ss")+"  "+s+Environment.NewLine);}
    void Open(){
        try{
            serial=new SerialPort(ports.Text,115200,Parity.None,8,StopBits.One){DtrEnable=true,RtsEnable=false,WriteTimeout=350,ReadTimeout=150};
            serial.Open();dirty=false;flight=null;buffer="";deadline=DateTime.UtcNow.AddSeconds(5);lastSend=DateTime.UtcNow;
            SetState(false,"Checking firmware.","Waiting for OMER RGBW DMX v2.");
            Log("Opened "+serial.PortName);Send("help");
        }catch(Exception e){ClosePort("Could not connect",e.Message);}
    }
    void ClosePort(string stat,string description){
        SerialPort p=serial;serial=null;if(p!=null){try{p.Close();}catch{}p.Dispose();}
        dirty=false;flight=null;buffer="";SetState(false,stat,description);if(description.Length>0)Log(description);
    }
    bool Send(string cmd){
        try{serial.Write(cmd+"\n");return true;}catch(Exception e){ClosePort("Serial error",e.Message);return false;}
    }
    string Payload(){return ((int)address.Value)+" "+target[0]+" "+target[1]+" "+target[2]+" "+target[3];}
    void Queue(){
        if(!ready)return;dirty=true;for(int i=0;i<4;i++)valueLabels[i].Text=target[i].ToString();
        confirmed.Text="Sending.";confirmed.ForeColor=Muted;
    }
    void Preset(int n){
        if(!ready)return;updating=true;for(int i=0;i<4;i++){target[i]=i==n?96:0;sliders[i].Value=target[i];}
        updating=false;Queue();
    }
    void Receive(string line){
        line=line.Trim();if(line.Length==0)return;Log(line);
        if(line=="OMER RGBW DMX v2"){
            if(!ready){SetState(true,"Connected  •  "+serial.PortName,"Manual mode; four color channels.");Preset(-1);}
            return;
        }
        if(line.StartsWith("SPOT ",StringComparison.Ordinal)&&flight!=null&&line.Substring(5)==flight){
            flight=null;if(!dirty){confirmed.Text="Confirmed by Nano";confirmed.ForeColor=Accent;}
        }else if(line.IndexOf("error",StringComparison.OrdinalIgnoreCase)>=0||line.IndexOf("failed",StringComparison.OrdinalIgnoreCase)>=0)
            ClosePort("Firmware error",line);
    }
    void Poll(){
        if(serial==null)return;
        try{
            buffer+=serial.ReadExisting();if(buffer.Length>8192){ClosePort("Serial error","Unexpected serial response.");return;}
            int end;while(serial!=null&&(end=buffer.IndexOf('\n'))>=0){string line=buffer.Substring(0,end);buffer=buffer.Substring(end+1);Receive(line);}
            if(serial==null)return;DateTime now=DateTime.UtcNow;
            if(!ready){
                if(now>deadline){ClosePort("No firmware response","Upload the v2 firmware and reconnect.");return;}
                if((now-lastSend).TotalMilliseconds>1000){lastSend=now;Send("help");}return;
            }
            if(flight!=null){if(now>deadline)ClosePort("No acknowledgment","Reconnect; last DMX output may remain active.");return;}
            if(dirty&&(now-lastSend).TotalMilliseconds>=60){dirty=false;flight=Payload();lastSend=now;deadline=now.AddSeconds(2);Send("spot "+flight);}
        }catch(Exception e){ClosePort("Serial connection lost",e.Message);}
    }
}

