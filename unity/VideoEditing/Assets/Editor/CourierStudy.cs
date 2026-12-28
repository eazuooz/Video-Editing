using System;
using System.IO;
using UnityEngine;
using UnityEditor.SceneManagement;
using static UnityEngine.Mathf;
using P = UnityEngine.Color32;

namespace Yamyam.Tech {
    // Software pixel display. Each logical pixel occupies 6x6 output pixels.
    // The recorder runs without the GPU while another project is dubbing.
    public static class CourierStudy {
        const int W=320, H=180, Scale=6, Duration=240;
        static readonly P[] canvas = new P[W*H];
        static readonly P[] landscape = new P[W*H];
        static readonly P[] output = new P[W*H*Scale*Scale];
        static readonly string[] modes = {
            "fan","wings","mint","short","fast","glide","brake","forest","blue","raised","delivery"
        };
        static readonly string[] bot = {
            "  ##       ##  ",
            "  #o#     #o#  ",
            "  #oo#####oo#  ",
            "  #oyyyyyyyo#  ",
            " #yyywwwwyyyo# ",
            " #y#########o# ",
            " #y#..w..w.#o# ",
            " #o#..w..w.#o# ",
            " #oo#######or# ",
            "  #ooyyyyyor#  ",
            "   ##orror##   ",
            "     ####      "
        };
        static P C(int rgb)=>new P((byte)(rgb>>16),(byte)(rgb>>8),(byte)rgb,255);
        static readonly P Dark=C(0x19182e),White=C(0xfff7cd),Gold=C(0xffce49),Mint=C(0x62edcf);
        static void Rect(int x,int y,int w,int h,P c) {
            int left=Max(x,0),right=Min(x+w,W);
            if(right<=left)return;
            for(int j=Max(y,0);j<Min(y+h,H);j++)Array.Fill(canvas,c,j*W+left,right-left);
        }
        static void Sky(){
            for(int y=0;y<H;y++){
                float k=Clamp01((y-14)/142f);
                Rect(0,y,W,1,Color.Lerp(C(0x1a214e),C(0xcf7289),k*k));
            }
            var random=new System.Random(24);
            for(int i=0;i<110;i++){
                int x=random.Next(0,W),y=random.Next(0,106);
                Rect(x,y,1,1,White);
                if(i%12==0){Rect(x-1,y,3,1,White);Rect(x,y-1,1,3,White);}
            }
            for(int y=-20;y<=20;y++){
                int d=FloorToInt(Sqrt(400-y*y));
                Rect(262-d,39+y,d*2+1,1,White);
            }
            for(int i=0;i<10;i++){
                int x=random.Next(0,W-48),y=random.Next(58,109);
                Rect(x,y,50,1,C(0xf09991));
                Rect(x+14,y-1,17,1,C(0xf09991));
            }
            for(int layer=0;layer<3;layer++){
                for(int x=0;x<W;x++){
                    float height=Abs(Sin(x*.026f+layer*5))*.6f+Abs(Sin(x*.054f+layer))*.4f;
                    int top=140+layer*13-RoundToInt((45-layer*6)*height);
                    Rect(x,top,1,180,new[]{C(0x614777),C(0x40375f),C(0x232845)}[layer]);
                }
            }
            for(int i=0;i<35;i++){
                int x=random.Next(0,W),h=random.Next(5,22);
                for(int j=0;j<h;j++)Rect(x-j/4,155-h+j,1+2*(j/4),1,C(0x192139));
            }
            Array.Copy(canvas,landscape,canvas.Length);
        }
        static void Courier(int x,int y,int frame,bool wings,bool cool) {
            P orange=cool?C(0x20b592):C(0xf47738), edge=cool?C(0x285c72):C(0xbb404c);
            P top=cool?Mint:Gold;
            for(int j=0;j<bot.Length;j++){
                for(int i=0;i<bot[j].Length;i++){
                    char ch=bot[j][i];
                    if(ch==' ')continue;
                    P p=ch switch{'#'=>Dark,'y'=>top,'o'=>orange,'r'=>edge,'w'=>White,_=>C(0x285175)};
                    Rect(x-7+i,y-6+j,1,1,p);
                }
            }
            int phase=(frame/7)%4;
            if(wings){
                foreach(int dir in new[]{-1,1}){
                    for(int i=0;i<6;i++){
                        int px=x+dir*(6+i),py=y+1+(phase-2)*i/2;
                        Rect(px,py-2,1,6-i/2,Dark);Rect(px,py-1,1,4-i/2,White);
                    }
                }
            }else{
                Rect(x-2,y+6,4,3+phase,orange);
                Rect(x-1,y+6,2,4+phase,top);
            }
        }
        static void Tile(int left,int top,bool blue,bool lamp) {
            var hi=blue?C(0x7becff):C(0xbfea64);
            var mid=blue?C(0x3376b9):C(0x519653);
            var low=blue?C(0x2d3765):C(0x433257);
            if(lamp){
                Rect(left+2,top+3,4,5,low);Rect(left+1,top+2,6,4,mid);
                Rect(left+2,top+1,4,4,hi);Rect(left+3,top,2,2,White);
            }else{
                Rect(left,top,8,8,low);Rect(left,top,8,2,mid);Rect(left,top,8,1,hi);
                Rect(left+2,top,2,4,mid);Rect(left+5,top+6,2,1,mid);
            }
        }
        static void Ground(string mode){
            bool add=mode=="blue"||mode=="raised";
            int lampY=mode=="raised"?136:144;
            for(int i=0;i<W;i+=8){
                bool share=add && (i/16==10) && (152/16==lampY/16);
                Tile(i,152,share,false);
                Rect(i,160,8,H-160,Dark);
                for(int row=0;row<3;row++){
                    int x=i+((i/8+row*3)%5);
                    Rect(x,162+row*7,3,2,C(0x30263e));
                    Rect(x+2,162+row*7,2,1,C(0x53355a));
                }
            }
            if(add)Tile(160,lampY,true,true);
        }
        static Vector2 Position(int t,bool brake){
            Vector2 point=new Vector2(54,87);
            float vx=0;
            for(int f=0;f<t;f++){
                float target=f<90?1.35f:0;
                vx=MoveTowards(vx,target,(brake||f<90) ? .075f : .018f);
                point.x+=vx;
            }
            return point;
        }
        static void Draw(int which,int frame,StreamWriter csv){
            string mode=modes[which];
            Array.Copy(landscape,canvas,canvas.Length);
            Ground(mode);
            bool fan=which<5;
            if(fan){
                float rate=mode=="fast"?.76f:.39f;
                float d=Min(mode=="short"?32:61,Max(0,frame-12)*rate);
                for(int j=0;j<8;j++){
                    float a=j*PI/4;
                    int x=160+RoundToInt(Sin(a)*d),y=81-RoundToInt(Cos(a)*d);
                    Courier(x,y,frame,mode=="wings"||mode=="mint",mode=="mint");
                    csv.WriteLine($"{mode},{frame},{j},{x},{y},0");
                }
            }else if(which==5||which==6||mode=="delivery"){
                Vector2 p=Position(frame,which==6);
                int x=RoundToInt(p.x),y=RoundToInt(p.y);
                if(mode=="delivery"){
                    Rect(212,117,30,35,Dark);Rect(216,120,22,32,C(0x395280));
                    Rect(218,125,18,8,Mint);
                    if(x<211){
                        for(int i=-5;i<=5;i++)Rect(218-5+Abs(i),y+i,11-2*Abs(i),1,Gold);
                    }else{
                        for(int j=0;j<8;j++){
                            float a=j*PI/4;
                            float r=12+Min(14,Max(0,frame-141)*.38f);
                            Rect(218+RoundToInt(Sin(a)*r),y+RoundToInt(Cos(a)*r),3,3,Gold);
                        }
                    }
                }
                Courier(x,y,frame,true,true);
                csv.WriteLine($"{mode},{frame},0,{x},{y},{(frame<90?1:0)}");
            }else{
                csv.WriteLine($"{mode},{frame},0,160,{(mode=="raised"?136:144)},0");
            }
        }
        static void Rasterize(Texture2D screen){
            int pitch=W*Scale;
            for(int y=0;y<H;y++){
                int pos=(H-1-y)*Scale*pitch;
                for(int x=0;x<W;x++){
                    var color=canvas[y*W+x];
                    for(int i=0;i<Scale;i++) output[pos+x*Scale+i]=color;
                }
                for(int i=1;i<Scale;i++)Array.Copy(output,pos,output,pos+i*pitch,pitch);
            }
            screen.SetPixels32(output);
        }
        public static void Record(){
            if(!Application.isBatchMode)throw new InvalidOperationException("Batch only");
            string key=Environment.GetEnvironmentVariable("YAM_COURIER");
            if(!System.Text.RegularExpressions.Regex.IsMatch(key??"", @"^(pilot|full)[0-9]{2}$"))
                throw new ArgumentException("Choose an unused recording key");
            string dir="D:/YamyamProduction/sakurai-258/quality-20261220/captures/K05-"+key;
            if(Directory.Exists(dir))throw new IOException("Existing take");
            Directory.CreateDirectory(dir);
            bool pilot=key.StartsWith("pilot");
            EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
            Sky();
            var screen=new Texture2D(W*Scale,H*Scale,TextureFormat.RGBA32,false);
            screen.filterMode=FilterMode.Point;
            using var csv=new StreamWriter(Path.Combine(dir,"poses.csv"));
            csv.WriteLine("mode,frame,slot,x,y,input");
            using var encoder=new System.Diagnostics.Process();
            if(!pilot){
                var target=Path.Combine(dir,"courier.mp4");
                encoder.StartInfo=new System.Diagnostics.ProcessStartInfo("ffmpeg",
                    "-v error -nostdin -n -f rawvideo -pix_fmt rgba -s 1920x1080 -r 60 -i pipe:0 "+
                    "-vf vflip -filter_threads 2 -c:v libx264 -preset veryfast -threads 4 -crf 12 -g 60 "+
                    "-pix_fmt yuv420p -movflags +faststart \""+target+"\""){
                    UseShellExecute=false,CreateNoWindow=true,RedirectStandardInput=true};
                encoder.Start();
            }
            int count=0;
            try{
                for(int i=0;i<modes.Length;i++){
                    for(int t=0;t<Duration;t++){
                        if(pilot && t!=0 && t!=90 && t!=180)continue;
                        Draw(i,t,csv);
                        Rasterize(screen);
                        if(pilot)File.WriteAllBytes(Path.Combine(dir,$"{i:00}_{t:000}.png"),screen.EncodeToPNG());
                        else{
                            var bytes=screen.GetRawTextureData();
                            encoder.StandardInput.BaseStream.Write(bytes,0,bytes.Length);
                        }
                        count++;
                    }
                }
            }finally{
                if(!pilot){
                    encoder.StandardInput.Close();
                    encoder.WaitForExit();
                    if(encoder.ExitCode!=0)throw new IOException("Video conversion failed");
                }
                UnityEngine.Object.DestroyImmediate(screen);
            }
            File.WriteAllText(Path.Combine(dir,"captured.txt"),
                $"Unity {Application.unityVersion} · CPU Texture2D · {W*Scale}x{H*Scale} @ 60 · {count} frames");
        }
    }
}
