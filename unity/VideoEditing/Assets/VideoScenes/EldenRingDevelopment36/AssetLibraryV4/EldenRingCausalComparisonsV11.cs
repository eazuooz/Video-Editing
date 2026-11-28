using System;
using UnityEngine;

namespace Yamyam.EldenRingLibraryLessons
{
    public sealed partial class PrincipleDemo
    {
        // Each demonstration controls a cause; the compositor supplies source-grounded Korean labels.
        Action<float> CausalPrototype()
        {
            Floor("Same test route",0,0,10,6,0,Slate);
            var walls=new[]{Block("Left reusable wall",V(-1,1,0),V(2,2,.55f),Paper),
                Block("Right reusable wall",V(1,1,0),V(2,2,.55f),Paper)};
            var walker=Pawn("Character tests the opening",V(0,.02f,-2.2f),Gold);
            var width=Bar("Opening width",V(-.2f,.1f,0),V(.2f,.1f,0),.09f,Red);
            var detail=Group("Add art only after passage works",Vector3.zero);
            for(int side=-1;side<=1;side+=2){
                Block("Same-width detailed wall body",V(side*2.2f,1,0),V(2,2,.55f),WallStone11,detail);
                for(int row=0;row<4;row++)for(int column=0;column<3;column++)
                    Attach("rock",ChildCausal(detail,"Shared stone surface detail",V(side*2.2f+(column-1)*.62f,.05f+row*.48f,-.38f)),V(.66f,.45f,.5f),true);
            }
            FrameCamera(V(4.5f,5,-8),V(0,.6f,0),3.6f);
            return t=>{
                float edit=Second?Range(t,.35f,.52f):0;
                float half=Mathf.Lerp(.2f,1.2f,edit);
                walls[0].position=V(-half-1,1,0);walls[1].position=V(half+1,1,0);
                Segment(width,V(-half,.08f,0),V(half,.08f,0),.09f);Tint(width,edit>.8f?Aqua:Red);
                float walk=Second&&t>.52f?Range(t,.55f,.90f):Range(t,.04f,.28f);
                walker.position=V(0,.02f,Mathf.Lerp(-2.2f,Second&&t>.52f?2.2f:-.55f,walk));
                bool finishedDetail=Second&&t>.91f;
                detail.gameObject.SetActive(finishedDetail);
                foreach(var wall in walls)wall.gameObject.SetActive(!finishedDetail);
            };
        }

        Transform ChildCausal(Transform parent,string name,Vector3 p)
        {
            var child=Group(name,p);child.SetParent(parent,false);return child;
        }

        Action<float> CausalAtmosphere()
        {
            Floor("Same field in both tests",0,1,10,10,0,new Color(.29f,.38f,.25f));
            Attach("rock",Group("Fixed rock",V(0,0,0)),V(2.2f,1.8f,2),true);
            Attach("tower",Group("Distant structure",V(2,0,5)),V(1.7f,3.2f,1.7f),true);
            var actor=Pawn("Scale reference",V(-2,.02f,-.5f),Gold);
            var light=stage.Find("Key light").GetComponent<Light>();
            var ambient=RenderSettings.ambientLight;
            FrameCamera(V(4,3.7f,-8),V(0,1.1f,1),3.4f);
            return t=>{
                float dusk=Range(t,.24f,.8f);
                view.backgroundColor=Color.Lerp(new Color(.45f,.62f,.78f),new Color(.24f,.14f,.23f),dusk);
                light.color=Second?Color.Lerp(Color.white,new Color(1,.57f,.35f),dusk):Color.white;
                light.intensity=Second?Mathf.Lerp(1.18f,.4f,dusk):1.18f;
                RenderSettings.ambientLight=Second?Color.Lerp(ambient,new Color(.17f,.12f,.23f),dusk):ambient;
                RenderSettings.fog=Second;RenderSettings.fogMode=FogMode.Exponential;
                RenderSettings.fogDensity=Second?Mathf.Lerp(.005f,.035f,dusk):0;
                RenderSettings.fogColor=Color.Lerp(new Color(.55f,.64f,.72f),new Color(.32f,.23f,.3f),dusk);
                actor.position=V(-2+.2f*Mathf.Sin(t*2),.02f,-.5f);
            };
        }

        Action<float> CausalFlowers()
        {
            Floor("Meadow",0,1,10,9,0,new Color(.20f,.31f,.24f));
            Floor("Path remains fixed",0,1,1.3f,9,.01f,Slate);
            var flowers=new Transform[18];
            for(int i=0;i<18;i++){
                var g=Group("Move selected near flower",V((i%3-1)*.4f,0,-1.8f+(i/3)*.7f));flowers[i]=g;
                Block("Stem",V(0,.3f,0),V(.05f,.6f,.05f),Aqua,g);
                for(int k=0;k<5;k++){float a=k*Mathf.PI*2/5;Orb("Petal",V(Mathf.Cos(a)*.13f,.6f,Mathf.Sin(a)*.13f),.19f,Blue,g);}
            }
            // Distant coverage is irregular low vegetation, not a row of blue rectangular cards.
            for(int i=0;i<12;i++){
                float x=(i%2==0?-1:1)*(1.15f+(i%4)*.72f),z=2.7f+(i/4)*.57f+.14f*Mathf.Sin(i*2.1f);
                Attach("grass",Group("Distant shared foliage patch",V(x,.02f,z)),V(.8f,.28f,.62f),true,i*47);
                for(int k=0;k<4;k++)Orb("Distant flower color",V(x+.20f*Mathf.Sin(i+k*2.4f),.20f,z+.21f*Mathf.Cos(i*3+k)),.12f,Blue);
            }
            var walker=Pawn("Traveler needs a readable path",V(0,.02f,-3.2f),Gold);
            FrameCamera(V(3.4f,4.2f,-7.4f),V(0,.4f,1),3.6f);
            return t=>{
                float edit=Second?Range(t,.22f,.58f):0;
                for(int i=0;i<flowers.Length;i++){
                    float x=(i%3-1)*.4f;float target=(i%2==0?-1:1)*(1.1f+(i%3)*.28f);
                    flowers[i].position=V(Mathf.Lerp(x,target,edit),0,-1.8f+(i/3)*.7f);
                }
                walker.position=V(0,.02f,Mathf.Lerp(-3.2f,Second?3.6f:-2.4f,Range(t,.60f,.95f)));
            };
        }

        Action<float> CausalLandmark()
        {
            view.backgroundColor=ClearSky11;
            Floor("Same walkable survey ground",0,2,12,16,0,FieldGrass11);
            Floor("Same test route",0,-1.5f,4.2f,7,.02f,new Color32(124,129,88,255));
            Stone11("tower",V(0,0,8.5f),V(2.1f,4.2f,2));
            var pillar=Block("Only changed foreground pillar",V(.95f,1.5f,1.3f),V(1.15f,3,.8f),WallStone11);
            var player=Pawn("Survey the same two viewpoints",V(-1.2f,.025f,-4),Aqua);
            var begin=Ring("Repeat from identical start",V(-1.2f,.04f,-4),.5f,Aqua);
            var finish=Ring("Occlusion test viewpoint",V(1.2f,.04f,-1),.5f,Gold);
            Route(Paper,V(-1.2f,.04f,-4),V(1.2f,.04f,-1));
            for(int i=0;i<6;i++)Stone11("rock",V((i%2==0?-1:1)*3.4f,0,-3+i*1.6f),V(.5f,.4f,.6f));
            return t=>{
                float u=t<.45f?Range(t,.03f,.43f):t<.55f?1-Range(t,.45f,.55f):Range(t,.56f,.97f);
                Vector3 position=Vector3.Lerp(V(-1.2f,.025f,-4),V(1.2f,.025f,-1),u);
                player.localPosition=position;
                pillar.localPosition=V(Mathf.Lerp(.95f,-2.4f,Range(t,.47f,.55f)),1.5f,1.3f);
                ObserverCamera11(position+V(.6f,2.15f,-3),V(0,1.8f,8.5f),51);
                TintReferenceRing(finish,t>.55f?Aqua:Gold);
            };
        }

        Action<float> CausalHistory()
        {
            Floor("Three teaching stages",0,0,10,6,0,Slate);
            var past=Pawn("Past relationship A",V(-3,.02f,.5f),Gold);
            var related=Pawn("Past relationship B",V(-2,.02f,1.6f),Blue);
            var relation=Bar("Relationship becomes a design input",V(-2.6f,1,.5f),V(-2.2f,1,1.6f),.08f,Paper);
            var present=Pawn("Current encounter derived from background",V(.2f,.02f,.5f),Red);
            Attach("tower",Group("Trace in a present place",V(2.8f,0,1.4f)),V(1.2f,2.3f,1.2f),true);
            var viewer=Pawn("Player discovers the trace",V(4,.02f,-1.5f),Aqua);
            var links=new[]{Bar("Past to present",V(-1.5f,.3f,.5f),V(-.3f,.3f,.5f),.09f,Slate),
                Bar("Present to trace",V(.8f,.3f,.5f),V(2.1f,.3f,.5f),.09f,Slate)};
            FrameCamera(V(4,6,-10),V(0,.7f,.5f),3.9f);
            return t=>{
                present.gameObject.SetActive(t>.30f);Tint(links[0],t>.25f?Aqua:Slate);Tint(links[1],t>.55f?Aqua:Slate);
                viewer.position=Vector3.Lerp(V(4,.02f,-1.5f),V(2.8f,.02f,.3f),Range(t,.6f,.94f));
            };
        }

        Action<float> CausalHandoff(bool experience)
        {
            Floor("One shared corridor",0,0,11,8,0,Slate);
            var walls=new[]{Block("Left moving wall",V(-1.2f,1,0),V(2,2,.6f),Paper),Block("Right moving wall",V(1.2f,1,0),V(2,2,.6f),Paper)};
            var hero=Pawn("Player tests changed width",V(-.45f,.025f,-2.6f),Gold);
            var enemy=Pawn("Enemy tests opposite route",V(.45f,.025f,2.6f),Red);
            var torch=Orb("Fixed local light",V(-2,2,-1.2f),.2f,Gold);
            var light= torch.gameObject.AddComponent<Light>();light.type=LightType.Point;light.range=7;light.intensity=2.2f;light.shadows=LightShadows.Hard;
            var target=Orb("Visible target beyond wall",V(.8f,.7f,1.5f),.3f,Aqua);
            var sight=Bar("View check to target",V(.8f,.7f,-2.6f),V(.8f,.7f,1.5f),.04f,Red);
            var width=Bar("Actual gap",V(-.2f,.06f,0),V(.2f,.06f,0),.08f,Red);
            FrameCamera(V(4.5f,6,-9),V(0,.6f,0),4);
            return t=>{
                float change=Range(t,.13f,.37f),half=Mathf.Lerp(.2f,1.25f,change);
                walls[0].position=V(-half-1,1,0);walls[1].position=V(half+1,1,0);
                Segment(width,V(-half,.06f,0),V(half,.06f,0),.08f);Tint(width,change>.9f?Aqua:Red);
                float playerMove=Range(t,.39f,.60f),enemyMove=Range(t,.61f,.81f);
                hero.position=V(-.45f,.025f,Mathf.Lerp(-2.6f,2.6f,playerMove));
                enemy.position=V(.45f,.025f,Mathf.Lerp(2.6f,-2.6f,enemyMove));
                Physics.SyncTransforms();
                Vector3 origin=V(.8f,.7f,-2.6f),delta=target.position-origin;
                bool blocked=Physics.Raycast(origin,delta.normalized,delta.magnitude-.35f);
                Tint(sight,blocked?Red:Aqua);sight.gameObject.SetActive(!Second||t>.80f);
                // Geometry and the stationary point light produce the changed shadow; no status-only lighting claim.
            };
        }

        Action<float> CausalDetour()
        {
            Floor("Same encounter and surrounding field",0,0,10,6,0,Slate);
            var foe=Pawn("Encounter remains unchanged",V(2,.02f,0),Red);foe.localScale=Vector3.one*1.5f;
            var hero=Pawn("Return with new preparation",V(-4,.02f,0),Gold);
            var item=Orb("Preparation on alternate route",V(-.5f,.6f,2),.35f,Aqua);
            Route(Aqua,V(-2,.06f,0),V(-2,.06f,2),V(.5f,.06f,2),V(.5f,.06f,0));
            FrameCamera(V(4,6,-9),V(0,1.05f,0),4.5f);
            return t=>{
                Vector3 p;
                if(t<.25f)p=Vector3.Lerp(V(-4,.02f,0),V(-2,.02f,0),Range(t,.02f,.25f));
                else if(t<.5f)p=Vector3.Lerp(V(-2,.02f,0),V(-.5f,.02f,2),Range(t,.27f,.5f));
                else p=Vector3.Lerp(V(-.5f,.02f,2),V(.5f,.02f,0),Range(t,.60f,.93f));
                hero.position=p;item.gameObject.SetActive(t<.54f);
                if(t>.54f)Tint(foe,Red); // Opponent deliberately does not become weaker.
            };
        }

        Action<float> CausalExperience()
        {
            Floor("One concrete prototype and retained experience",0,0,11,8,0,Slate);
            var worker=Pawn("Developer tests actual passage",V(0,.025f,-2.7f),Gold);
            var left=Block("Initial left wall",V(-1.2f,1,0),V(2,2,.55f),Paper);
            var right=Block("Only edited right wall",V(1.2f,1,0),V(2,2,.55f),Paper);
            var gap=Bar("Opening selected as test criterion",V(-.2f,.08f,0),V(.2f,.08f,0),.09f,Red);
            var record=Group("Visible before and after stored together",V(-3.3f,0,-2.0f));
            Block("Record board",V(0,.05f,0),V(2.2f,.1f,2),WallStone11,record);
            for(int row=0;row<2;row++){
                float half=row==0?.1f:.42f,z=row==0?-.42f:.42f;
                Block("Recorded left boundary",V(-half-.3f,.23f,z),V(.6f,.35f,.25f),Paper,record);
                Block("Recorded right boundary",V(half+.3f,.23f,z),V(.6f,.35f,.25f),Paper,record);
                Block("Recorded gap",V(0,.14f,z),V(half*2,.12f,.12f),row==0?Red:Aqua,record);
            }
            var connection=Bar("Consult previous gap result",V(-2.3f,.3f,-2.0f),V(0,.3f,0),.07f,Gold);
            var priority=Ring("Choose width to test first",V(0,.09f,0),.55f,Gold);
            FrameCamera(V(4,6,-9),V(-.5f,.75f,0),4.3f);
            return t=>{
                float change=Range(t,.50f,.65f);
                right.position=V(1.2f+1.3f*change,1,0);
                Segment(gap,V(-.2f,.08f,0),V(.2f+1.3f*change,.08f,0),.09f);Tint(gap,change>.9f?Aqua:Red);
                float z=t<.65f?Mathf.Lerp(-2.7f,-.65f,Range(t,.08f,.30f)):Mathf.Lerp(-.65f,2.3f,Range(t,.67f,.94f));
                worker.position=V(.0f,.025f,z);
                record.gameObject.SetActive(Second||t>.75f);
                connection.gameObject.SetActive(Second&&t>.24f&&t<.65f);
                priority.gameObject.SetActive(Second&&t>.24f&&t<.65f);
                // Next work consults a concrete recorded failure and fix, not an invented speedup measurement.
            };
        }

        Action<float> CausalWeight()
        {
            Floor("Same weapons and equal comparison lanes",0,0,10,6,0,Slate);
            var rigs=new WalkthroughActor[2];var roots=new Transform[2];
            for(int i=0;i<2;i++){
                roots[i]=Pawn("Same sword motion comparison "+i,V(i==0?-1.35f:1.35f,.02f,0),i==0?Aqua:Gold);
                rigs[i]=walkthroughActors[walkthroughActors.Count-1];rigs[i].FixedFacing=true;
                var tool=Group("Identical shared sword",Vector3.zero);Attach("sword",tool,V(.3f,1.3f,.3f),true);
                var rig=rigs[i];rig.AfterPose=()=>{tool.position=rig.Arms[1].End.position;tool.rotation=rig.Root.rotation*Quaternion.Euler(20+rig.Cast*55,0,0);};
            }
            FrameCamera(V(0,2.2f,-7),V(0,.9f,0),2.05f);
            return t=>{
                for(int i=0;i<2;i++){
                    float prepare=Range(t,.12f,.40f),swing=Range(t,.45f,.64f),recover=Range(t,.69f,.93f);
                    rigs[i].Cast=Mathf.Clamp01(prepare-.55f*swing-.45f*recover);
                    float turn=i==0?0:-42*prepare+88*swing-46*recover;
                    roots[i].rotation=Quaternion.Euler(0,160+turn,0);
                    roots[i].position=V((i==0?-1.35f:1.35f)+(i==0?0:.28f*swing-.28f*recover),.02f,0);
                }
            };
        }

        Action<float> CausalChoir()
        {
            var old=ObservedChoir28();
            // Source of the sound and its location are explanatory; never synthesize an alleged original recording.
            return t=>old(t);
        }

        Action<float> CausalProjection()
        {
            var old=ObservedProjection();
            var sticker=Footprint(V(-1,.06f,-.65f));
            Vector3 screen=Vector3.zero;bool initial=true;
            return t=>{
                old(t);
                if(initial){screen=view.WorldToViewportPoint(V(-1,.06f,-.65f));initial=false;}
                // Intentionally wrong screen-fixed comparator, distinct from the retained reconstructed surface point.
                sticker.position=view.ViewportToWorldPoint(screen);sticker.gameObject.SetActive(!Second&&t<.5f);
            };
        }

        Action<float> CausalCooperation()
        {
            Floor("Summoning before shared battle",0,0,10,6,0,Slate);
            var host=Pawn("Host chooses a player summon sign",V(-3,.02f,-1),Gold);
            var placed=Ring("Guest places sign in own world",V(-1,.04f,-1),.5f,Aqua);
            var sign=Ring("Host reveals the matching sign",V(-1,.07f,-1),.6f,Gold);
            var guest=Pawn("Other player joins after selection",V(-1,.02f,-1),Aqua);
            var foe=Pawn("Same opponent for both players",V(3,.02f,1),Red);foe.localScale=Vector3.one*1.4f;
            var hostRig=walkthroughActors[walkthroughActors.Count-3];var guestRig=walkthroughActors[walkthroughActors.Count-2];
            var tool=Orb("Host uses reveal item",V(-2.7f,.8f,-1),.22f,Gold);
            var selection=Bar("Host selects revealed sign",V(-2.8f,.4f,-1),V(-1,.07f,-1),.055f,Gold);
            FrameCamera(V(4,5,-9),V(0,.8f,0),3.7f);
            return t=>{
                bool joined=Second||t>=.75f;
                host.gameObject.SetActive(Second||t>=.25f);guest.gameObject.SetActive(joined||t<.24f);
                placed.gameObject.SetActive(!Second&&t>=.12f&&t<.42f);
                sign.gameObject.SetActive(!Second&&t>=.43f&&t<.75f);
                tool.gameObject.SetActive(!Second&&t>=.30f&&t<.50f);
                selection.gameObject.SetActive(!Second&&t>=.56f&&t<.75f);
                host.position=V(-3,.02f,-1);guest.position=V(-1,.02f,-1);
                guestRig.Cast=!Second&&t<.24f?Range(t,.02f,.12f):0;
                hostRig.Cast=!Second&&t>=.30f&&t<.5f?.7f:0;
                if(joined){
                    float move=Second?Range(t,.08f,.68f):0;
                    host.position=Vector3.Lerp(V(-3,.02f,-1),V(1.5f,.02f,1),move);
                    guest.position=TwoLegRoute20(V(-1,.02f,-1),V(3,.02f,-1.2f),V(3,.02f,-.4f),move,.7f);
                    hostRig.Cast=Second?Range(t,.71f,.83f)*(1-Range(t,.88f,1)):0;
                    guestRig.Cast=Second?Range(t,.84f,.96f):0;
                }
            };
        }
    }
}
