using System;
using System.Collections.Generic;
using UnityEngine;

namespace Yamyam.EldenRingLibraryLessons
{
    public sealed partial class PrincipleDemo
    {
        Action<float> CausalFogReference()
        {
            // Side-on view of one camera ray. Density values are illustrative, not game data.
            Floor("Atmosphere cross section",0,0,11,5,0,Slate);
            FrameCamera(V(1,6,-11),V(0,.9f,0),3.4f);
            Block("Camera body at ray origin",V(-4.45f,1.0f,0),V(.55f,.45f,.45f),Gold);
            var lens=Shape(PrimitiveType.Cylinder,"Camera lens",V(-4.1f,1,0),V(.3f,.22f,.3f),Gold);
            lens.localRotation=Quaternion.Euler(0,0,90);
            var rock=Group("Shared rock at the ray surface",V(4.1f,0,0));
            Attach("rock",rock,V(1.35f,2,1.35f),true);
            var rockSurfaces=rock.GetComponentsInChildren<Renderer>();
            var detail=Bar("Rock detail fades with integrated fog",V(3.9f,.6f,-.42f),V(4.2f,1.45f,-.42f),.08f,Slate);
            var ray=Bar("Camera-to-surface ray",V(-3.85f,1,0),V(3.75f,1,0),.055f,Gold);
            var points=new Transform[24];var cloud=new Transform[24];
            for(int i=0;i<24;i++){
                float x=-3.7f+i*.31f;
                points[i]=Orb("Density sampling point "+i,V(x,1,-.08f),.13f,Aqua);
                cloud[i]=Block("Local fog density column "+i,V(x,.32f,.65f),V(.24f,.08f,.48f),Paper);
            }
            var cursor=Orb("Currently examined sample",V(-3.7f,1,-.1f),.21f,Gold);
            var total=Block("Accumulated obscuring effect",V(-3.7f,.16f,-1.15f),V(.01f,.2f,.35f),Aqua);
            var far=Bar("One analytic far interval, not one density sample",V(-.9f,1.45f,.45f),V(3.45f,1.45f,.45f),.14f,Blue);
            var nearBrace=Bar("Near detailed interval",V(-3.7f,1.45f,.45f),V(-1.2f,1.45f,.45f),.14f,Aqua);
            return t=>{
                bool hybrid=Second&&t>=.53f;
                int count=Second?24:Mathf.Clamp(Mathf.FloorToInt(Range(t,.24f,.76f)*24),0,24);
                float tau=0;
                for(int i=0;i<24;i++){
                    // One dense nearby pocket, then uniform far air. The integral is identical
                    // when the uniform far interval replaces its individual numerical samples.
                    float density=i>=3&&i<=6?.24f:.045f;
                    cloud[i].localScale=V(.24f,.10f+density*2.2f,.48f);
                    cloud[i].localPosition=V(-3.7f+i*.31f,.05f+cloud[i].localScale.y*.5f,.65f);
                    points[i].gameObject.SetActive(t>=.20f&&(!hybrid||i<9));
                    Tint(points[i],i<count?Aqua:Slate);
                    cloud[i].gameObject.SetActive(t>=.20f);
                    if(i<count&&(!hybrid||i<9))tau+=density;
                }
                if(hybrid)tau+=(24-9)*.045f;
                float opacity=1-Mathf.Exp(-tau);
                if(!Second&&t<.76f)opacity*=Range(t,.47f,.76f);
                foreach(var surface in rockSurfaces)
                    surface.sharedMaterial=Paint(Color.Lerp(new Color(.22f,.31f,.36f),Paper,opacity));
                Tint(detail,Color.Lerp(Slate,Paper,opacity));
                total.localScale=V(Mathf.Max(.01f,opacity*6),.2f,.35f);
                total.localPosition=V(-3.7f+opacity*3,.16f,-1.15f);
                cursor.localPosition=V(-3.7f+Mathf.Min(hybrid?8:23,count)*.31f,1,-.1f);
                cursor.gameObject.SetActive(!Second&&t>=.24f&&t<.80f);
                Segment(ray,V(-3.85f,1,0),V(Mathf.Lerp(-3.85f,3.75f,Range(t,0,.20f)),1,0),.055f);
                far.gameObject.SetActive(hybrid);nearBrace.gameObject.SetActive(hybrid);
            };
        }

        Action<float> CausalNavigationReference()
        {
            Floor("Same walkable field",0,0,10,7,0,Slate);
            Attach("rock",Group("Fixed obstacle",Vector3.zero),V(2.7f,1.9f,2.7f),true);
            var player=Pawn("Current target, visibly moves before replanning",V(3,.03f,-2),Gold);
            var enemy=Pawn("Following enemy",V(-4,.03f,0),Red);
            var tiles=new List<Transform>();
            for(int x=-4;x<=4;x++)for(int z=-3;z<=3;z++)if(!(Mathf.Abs(x)<=1&&Mathf.Abs(z)<=1))
                tiles.Add(Block("Walkable connected region",V(x,.015f,z),V(.85f,.025f,.85f),Aqua));
            var first=CausalRoute(new Vector2Int(-4,0),new Vector2Int(3,-2));
            var changed=CausalRoute(new Vector2Int(-4,0),new Vector2Int(3,2));
            var lines=new Transform[20];for(int i=0;i<20;i++)lines[i]=Bar("Computed route",Vector3.zero,Vector3.one,.075f,Gold);
            FrameCamera(V(5,8,-10),V(0,.4f,0),4.0f);
            return t=>{
                bool routed=Second||t>=.36f;bool replanned=Second&&t>=.48f;
                player.position=V(3,.03f,Second?Mathf.Lerp(-2,2,Range(t,.12f,.40f)):-2);
                var path=replanned?changed:first;
                foreach(var tile in tiles)tile.gameObject.SetActive(routed);
                for(int i=0;i<20;i++){
                    lines[i].gameObject.SetActive(routed&&i<path.Count-1);
                    if(i<path.Count-1)Segment(lines[i],path[i]+V(0,.08f,0),path[i+1]+V(0,.08f,0),.075f);
                }
                if(!routed)enemy.position=Vector3.Lerp(V(-4,.03f,0),V(-1.6f,.03f,-.68f),Range(t,.02f,.24f));
                else if(!Second&&t<.48f)enemy.position=Vector3.Lerp(V(-1.6f,.03f,-.68f),first[0],Range(t,.36f,.48f));
                else{
                    float u=Second?Range(t,.52f,.97f):Range(t,.49f,.97f);
                    float f=u*(path.Count-1);int k=Mathf.Min(path.Count-2,Mathf.FloorToInt(f));
                    enemy.position=Vector3.Lerp(path[k],path[k+1],f-k);
                }
            };
        }

        Action<float> CausalPlaytestReference()
        {
            Floor("Lower courtyard beneath two towers",0,0,12,8,-.04f,PathStone11);
            for(int side=-1;side<=1;side+=2){
                Stone11("tower",V(side*2.8f,0,1),V(2,1.75f,2));
                Floor("Walkable tower deck",side*2.8f,1,2,2,1.80f,WallStone11);
            }
            for(int i=0;i<9;i++)Block("Approach stair",V(-4.9f+i*.23f,(i+1)*.10f,1),V(.25f,(i+1)*.20f,1),WallStone11);
            var bridge=Block("Proposed playable bridge",V(0,1.68f,1),V(3.6f,.24f,1.1f),Aqua);
            var destination=Ring("Destination on the other tower",V(2.8f,1.835f,1),.42f,Gold);
            var player=Pawn("Human test player on the deck",V(-4.9f,0,1),Gold);
            var rig=walkthroughActors[walkthroughActors.Count-1];rig.FixedFacing=true;player.rotation=Quaternion.Euler(0,90,0);
            var tester=Pawn("Automated traversal of the same route",V(-2.8f,1.82f,1),Blue);
            var testerRig=walkthroughActors[walkthroughActors.Count-1];testerRig.FixedFacing=true;tester.rotation=Quaternion.Euler(0,90,0);
            var fault=Block("Injected test obstacle on bridge",V(.8f,2.10f,1),V(.22f,.6f,1.05f),Red);
            var report=Ring("Geometric collision location recorded",V(.8f,1.845f,1),.48f,Red);
            FrameCamera(V(5,6,-10),V(0,1.3f,1),3.9f);
            return t=>{
                bool auto=Second&&t>=.53f;
                bridge.gameObject.SetActive(Second||t>=.44f);destination.gameObject.SetActive(!auto);
                player.gameObject.SetActive(!auto);tester.gameObject.SetActive(auto);fault.gameObject.SetActive(auto);
                if(!Second){
                    float u=Range(t,.02f,.20f);float x=Mathf.Lerp(-4.9f,-2.8f,u);
                    float y=Mathf.Min(1.8f,Mathf.Ceil(u*9)*.2f);
                    if(t>=.20f){x=Mathf.Lerp(-2.8f,2.8f,Range(t,.55f,.93f));y=1.82f;}
                    player.position=V(x,y,1);
                }else player.position=V(Mathf.Lerp(-2.8f,2.8f,Range(t,.06f,.48f)),1.82f,1);
                // Actual geometric stop and report on this model, not an invented game FPS measurement.
                float requestedX=Mathf.Lerp(-2.8f,2.8f,Range(t,.56f,.94f));
                const float stopX=.48f;bool collision=auto&&requestedX>=stopX;
                tester.position=V(Mathf.Min(requestedX,stopX),1.82f,1);
                report.gameObject.SetActive(collision);
            };
        }

        void TintReferenceRing(Transform ring, Color color)
        {
            // Ring is a parent transform: tint its visible edge renderers, not the empty parent.
            foreach(var edge in ring.GetComponentsInChildren<Renderer>(true))
                edge.sharedMaterial=Paint(color);
        }

        Action<float> CausalFieldToDungeonReference()
        {
            view.backgroundColor=ClearSky11;
            Floor("Raised field to castle entry",0,-3.8f,20,10,1.28f,FieldGrass11);
            Floor("Lower castle courtyard",0,7,12,12,-.02f,PathStone11);
            Stone11("tower",V(-6,0,8),V(3.1f,5.7f,3.1f));
            Stone11("cliff",V(6,0,9),V(5,4,5));
            for(int i=0;i<4;i++)Tree(V(-4.5f+i*3.2f,1.3f,-2.1f+(i%2)*1.2f),.7f+.13f*i);
            Paving11(0,-.3f,4,3.8f,1.3f);
            Paving11(0,6.5f,10.5f,3.8f,0);
            var a=V(0,1.3f,4);var b=V(0,0,6.5f);
            var ramp=Group("Continuous walkable stair slope",(a+b)*.5f);
            ramp.localRotation=Quaternion.FromToRotation(Vector3.forward,(b-a).normalized);
            Block("Walk surface",V(0,-.12f,0),V(2,.24f,Vector3.Distance(a,b)),PathStone11,ramp);
            for(int i=0;i<9;i++)Block("Stair tread line",V(0,.008f,(i-4)*.30f),V(2,.018f,.035f),WallStone11,ramp);
            // The left branch stays below the raised walk, so both alternatives remain legible.
            Floor("Lower route visible beside the stair",-2.6f,5.5f,2.6f,7,0,PathStone11);
            for(int side=-1;side<=1;side+=2)
                    for(int i=0;i<5;i++)Block("Castle masonry enclosing the near route",V(side*2.45f,2.45f,1.5f+i*.62f),V(.55f,2.3f,.65f),WallStone11);
            Arch11("Castle entry",V(0,1.3f,.9f),4.1f,2.3f,WallStone11);
            Arch11("Lower exit",V(0,0,8),2.7f,2.0f,WallStone11);
            var guard=Pawn("Near route enemy",V(-2.7f,0,5.8f),Red);
            var fieldA=Ring("Distant optional tower",V(-6,.045f,7),1.0f,Aqua);
            var fieldB=Ring("Chosen castle destination",V(0,1.345f,.9f),1.0f,Gold);
            var lower=Ring("Lower path option",V(-2.7f,.045f,4.5f),.43f,Aqua);
            var upper=Ring("Upper path option",V(0,1.345f,3.7f),.43f,Gold);
            Route(Paper,V(0,1.33f,-4),V(-4,1.33f,0),V(-6,.03f,7));
            Route(Gold,V(0,1.34f,-4),V(0,1.34f,3.8f));
            var player=Pawn("One continuous traveler",V(0,1.3f,-6),Gold);
            var rig=walkthroughActors[walkthroughActors.Count-1];
            rig.GroundHeight=p=>Mathf.Lerp(1.3f,0,Mathf.Clamp01((p.z-4)/2.5f));
            return t=>{
                float z;
                if(t<.32f)z=Mathf.Lerp(-6,-2,Range(t,.04f,.30f));
                else if(t<.54f)z=Mathf.Lerp(-2,2.9f,Range(t,.32f,.54f));
                else z=Mathf.Lerp(2.9f,8.2f,Range(t,.58f,.94f));
                float y=rig.GroundHeight(V(0,0,z));var point=V(0,y,z);player.position=point;
                fieldA.gameObject.SetActive(t<.36f);fieldB.gameObject.SetActive(t<.54f);
                lower.gameObject.SetActive(t>=.54f);upper.gameObject.SetActive(t>=.54f);
                guard.rotation=Quaternion.Euler(0,180+12*Mathf.Sin(t*8),0);
                float near=Range(t,.32f,.54f),overview=Range(t,.80f,.96f);
                Vector3 offset=Vector3.Lerp(V(.8f,2.9f,-4.8f),V(.5f,2.3f,-3.9f),near);
                offset+=V(-2.2f,2.1f,-.7f)*overview;
                Vector3 look=point+Vector3.Lerp(V(0,1.4f,7),V(0,.8f,2.4f),near);
                look=Vector3.Lerp(look,V(-1,.6f,5.6f),overview);
                FollowObserver11(point,offset,look,Mathf.Lerp(59,55,near));
            };
        }

        Action<float> CausalHistoryTraceReference()
        {
            // An invented relationship/place example; no specific Elden Ring lore is asserted.
            Floor("Same place across the teaching timeline",0,0,9,8,0,PathStone11);
            var intact=Group("Earlier intact gate",Vector3.zero);
            Block("Left intact pillar",V(-1.5f,1.45f,1.9f),V(.6f,2.9f,.6f),WallStone11,intact);
            Block("Right intact pillar",V(1.5f,1.45f,1.9f),V(.6f,2.9f,.6f),WallStone11,intact);
            Block("Intact lintel",V(0,2.9f,1.9f),V(3.6f,.55f,.6f),WallStone11,intact);
            var broken=Group("Present damaged gate",Vector3.zero);
            Block("Retained left pillar",V(-1.5f,.8f,1.9f),V(.6f,1.6f,.6f),WallStone11,broken);
            Block("Retained right pillar",V(1.5f,1.45f,1.9f),V(.6f,2.9f,.6f),WallStone11,broken);
            var rubble=Block("Fallen lintel",V(-.1f,.25f,2.8f),V(2.5f,.5f,.6f),WallStone11,broken);
            rubble.localRotation=Quaternion.Euler(0,24,0);
            // The same three-part symbol survives on the gate and on the present inhabitant.
            var mark=Group("Persistent original emblem",V(1.49f,1.65f,1.54f));
            for(int i=0;i<3;i++)Block("Emblem bar",V((i-1)*.15f,-i*.07f,0),V(.08f,.42f-i*.07f,.04f),Gold,mark);
            var first=Pawn("Invented earlier person A",V(-1,0,-.2f),Gold);
            var second=Pawn("Invented earlier person B",V(1,0,-.2f),Blue);
            var relationship=Bar("Illustrative earlier relationship",V(-.7f,1,-.2f),V(.7f,1,-.2f),.07f,Gold);
            var inhabitant=Pawn("Present encounter at this same place",V(1,0,-.2f),Blue);
            var presentRig=walkthroughActors[walkthroughActors.Count-1];presentRig.FixedFacing=true;
            var shield=Block("Current inhabitant retains the emblem",Vector3.zero,V(.44f,.6f,.08f),Slate);
            var badge=new Transform[3];
            for(int i=0;i<3;i++)badge[i]=Block("Matching present emblem",Vector3.zero,V(.055f,.30f-i*.045f,.04f),Gold);
            presentRig.AfterPose=()=>{
                var hand=stage.InverseTransformPoint(presentRig.Arms[0].End.position);shield.localPosition=hand+V(0,0,-.1f);
                for(int i=0;i<3;i++)badge[i].localPosition=shield.localPosition+V((i-1)*.1f,-i*.045f,-.07f);
            };
            var viewer=Pawn("Player approaches and observes the surviving trace",V(-.3f,0,-3.5f),Aqua);
            var trace=Ring("Visible surviving trace",V(1.49f,.05f,1.54f),.52f,Gold);
            first.rotation=Quaternion.Euler(0,90,0);second.rotation=Quaternion.Euler(0,-90,0);
            FrameCamera(V(4.6f,4.5f,-8.2f),V(0,1,0),3.5f);
            return t=>{
                bool now=t>=.40f;bool discover=Second&&t>=.61f;
                intact.gameObject.SetActive(!now);broken.gameObject.SetActive(now);
                first.gameObject.SetActive(!now);second.gameObject.SetActive(!now);relationship.gameObject.SetActive(!now);
                inhabitant.gameObject.SetActive(now);shield.gameObject.SetActive(now);
                foreach(var item in badge)item.gameObject.SetActive(now);
                viewer.gameObject.SetActive(discover);trace.gameObject.SetActive(discover&&t>.82f);
                viewer.position=Vector3.Lerp(V(-.3f,0,-3.5f),V(.1f,0,.9f),Range(t,.61f,.90f));
                presentRig.Cast=.2f*Mathf.Sin(Mathf.Clamp01((t-.4f)/.3f)*Mathf.PI);
                if(discover)FrameCamera(Vector3.Lerp(V(4.6f,4.5f,-8.2f),V(3.7f,2.9f,-5),Range(t,.61f,.93f)),V(.5f,1.3f,.8f),Mathf.Lerp(3.5f,2.5f,Range(t,.61f,.93f)));
            };
        }

        Action<float> CausalVistaReference()
        {
            var original=VistaV8();
            var player=stage.Find("Landscape traveller");
            // The same near tree in both states crosses the distant silhouette.
            foreach(string name in new[]{"A foreground canopy/Tall comparison tree 3","B low foreground growth/Low comparison tree 3"})
            {
                var tree=stage.Find(name);tree.localPosition=V(-.46f,VistaGroundV8(-.46f,-3.5f),-3.5f);
            }
            return t=>{
                original(t);
                // Same camera and traveler in both vegetation states; tree size alone changes.
                const float cameraZ=-11.5f,playerZ=-7.85f;
                float playerX=VistaPathCenterV8(playerZ);
                player.localPosition=V(playerX,VistaGroundV8(playerX,playerZ)+.045f,playerZ);
                player.localRotation=Quaternion.Euler(0,Mathf.Rad2Deg*Mathf.Atan2(VistaPathCenterV8(playerZ+.4f)-playerX,.4f),0);
                FrameCamera(V(VistaPathCenterV8(cameraZ)-.32f,2.45f,cameraZ),V(.62f,1.94f,12f),3f);
            };
        }

        Action<float> CausalRetryReference()
        {
            Floor("Same cave training floor",0,0,9,7,0,new Color32(114,103,87,255));
            Stone11("cliff",V(-3.6f,0,2.3f),V(1.6f,2.8f,2));
            Stone11("rock",V(3.3f,0,2.5f),V(1.5f,1.2f,1.5f));
            var attacker=Pawn("Same foot attacker and leap",V(0,0,1.5f),Gold);
            var ar=walkthroughActors[walkthroughActors.Count-1];ar.FixedFacing=true;
            attacker.rotation=Quaternion.Euler(0,180,0);
            var player=Pawn("Same response direction, changed start time",V(.3f,0,-1.2f),Aqua);
            var pr=walkthroughActors[walkthroughActors.Count-1];pr.FixedFacing=true;
            var blade=Block("Weapon bound to animated hand",Vector3.zero,Vector3.one,Paper);
            var tipMark=Orb("Weapon tip",Vector3.zero,.12f,Gold);
            var cue=Ring("Preparation clue",V(0,.035f,1.5f),.55f,Gold);
            var region=Ring("Unchanged illustrative strike region",V(0,.04f,-1.2f),.8f,Red);
            var result=Ring("Measured overlap result",V(.3f,.05f,-1.2f),.34f,Red);
            var healthBack=Block("Player model health background",V(0,2.35f,-1.2f),V(1.3f,.14f,.1f),Slate);
            var health=Block("Health changes only after model contact",V(0,2.36f,-1.26f),V(1.25f,.11f,.09f),Aqua);
            float weaponDown=0;
            ar.AfterPose=()=>{
                Vector3 wrist=stage.InverseTransformPoint(ar.Arms[1].End.position);
                Vector3 tip=Vector3.Lerp(wrist+V(0,1.4f,.1f),V(0,.2f,-1.2f),weaponDown);
                Segment(blade,wrist,tip,.085f);tipMark.localPosition=tip;
            };
            FrameCamera(V(5,4.1f,-7.8f),V(0,1,0),3.3f);
            return t=>{
                bool early=Second&&t>=.5f;
                float phase=Second?(early?Range(t,.51f,1):Range(t,0,.49f)):t;
                float prep=Range(phase,.08f,.33f),jump=Range(phase,.38f,.62f),recovery=Range(phase,.72f,.97f);
                // Cast lowers the rig and bends its legs while keeping the soles grounded.
                // Moving the complete root below the floor would bury the feet.
                attacker.position=V(0,.025f+1.25f*4*jump*(1-jump),Mathf.Lerp(1.5f,-.45f,jump));
                ar.GroundHeight=null;ar.Cast=.85f*prep*(1-recovery);
                weaponDown=Range(phase,.49f,.62f)*(1-recovery);
                float responseAt=early?.39f:.66f;
                float evade=Range(phase,responseAt,responseAt+.23f);
                player.position=V(.3f+1.7f*evade,0,-1.2f-.25f*evade);
                pr.Cast=.2f*Mathf.Sin(evade*Mathf.PI);
                float eventEvade=Range(.62f,responseAt,responseAt+.23f);
                Vector3 atContact=V(.3f+1.7f*eventEvade,0,-1.2f-.25f*eventEvade);
                bool hit=Vector3.Distance(atContact,V(0,0,-1.2f))<=.8f;
                cue.gameObject.SetActive(phase>=.08f&&phase<.38f);
                region.gameObject.SetActive(phase>=.49f&&phase<.74f);
                result.gameObject.SetActive(phase>=.62f);result.position=player.position+V(0,.045f,0);
                TintReferenceRing(result,hit?Red:Aqua);
                float remain=phase>=.62f&&hit?.52f:1f;
                healthBack.position=player.position+V(0,2.35f,0);
                health.position=player.position+V(-.625f*(1-remain),2.36f,-.06f);
                health.localScale=V(1.25f*remain,.11f,.09f);
            };
        }

        Action<float> CausalTelegraphReference()
        {
            Floor("Same training arena for both responses",0,0,10,7,0,new Color32(115,106,86,255));
            Stone11("cliff",V(3,0,3),V(3,2.1f,1.7f));
            var opponent=Pawn("Unchanged attacker",V(-.62f,0,1),Gold);
            var attackRig=walkthroughActors[walkthroughActors.Count-1];attackRig.FixedFacing=true;
            var player=Pawn("Only response time changes",V(.6f,0,-1.33f),Aqua);
            var playerRig=walkthroughActors[walkthroughActors.Count-1];playerRig.FixedFacing=true;
            player.rotation=Quaternion.Euler(0,0,0);
            var weapon=Block("Hand bound training club",Vector3.zero,Vector3.one,Paper);
            var head=Orb("Visible club end",Vector3.zero,.25f,Gold);
            var anticipation=Ring("Weapon preparation cue",V(-.62f,.035f,1),.65f,Gold);
            var contact=Ring("Illustrative active ground region",V(.22f,.035f,-.7f),.77f,Red);
            var result=Ring("Contact result at player's feet",V(.6f,.045f,-1.33f),.34f,Red);
            float strike=0;
            attackRig.AfterPose=()=>{
                var wrist=stage.InverseTransformPoint(attackRig.Arms[1].End.position);
                // The club visibly crosses the highlighted region at the strike event.
                Vector3 tip=Vector3.Lerp(wrist+V(0,1.35f,0),V(.22f,.18f,-.7f),strike);
                Segment(weapon,wrist,tip,.08f);head.localPosition=tip;
            };
            FrameCamera(V(3.8f,4,-7.6f),V(.1f,1,0),3.2f);
            return t=>{
                bool earlier=Second&&t>=.5f;
                // Verification repeats our own fixed attack; actual game footage is never replayed.
                // The first explanation names a complete attack, then revisits its preparation cue.
                // Both passes retain the same attack; only the verification changes response time.
                float phase=Second?(earlier?Range(t,.51f,1):Range(t,0,.49f)):
                    (t<.40f?Range(t,0,.39f):Range(t,.41f,1));
                float load=Range(phase,.08f,.42f),swing=Range(phase,.43f,.64f),recover=Range(phase,.72f,.96f);
                strike=swing*(1-recover);
                attackRig.Cast=.85f*load*(1-.7f*swing)*(1-recover);
                opponent.rotation=Quaternion.Euler(0,154-25*load+65*swing-40*recover,0);
                float responseAt=earlier?.43f:.67f;
                float evade=Range(phase,responseAt,responseAt+.24f);
                player.position=V(.60f+1.63f*evade,0,-1.33f-.72f*evade);
                playerRig.Cast=.18f*evade*(1-Range(phase,.85f,1));
                anticipation.gameObject.SetActive(phase>=.08f&&phase<.43f);
                contact.gameObject.SetActive(phase>=.56f&&phase<.72f);
                // Same event time, same radius and start in both trials; only responseAt varies.
                float responseAtContact=Range(.64f,responseAt,responseAt+.24f);
                var atContact=V(.60f+1.63f*responseAtContact,0,-1.33f-.72f*responseAtContact);
                bool hit=Vector3.Distance(atContact,V(.22f,0,-.7f))<=.77f;
                result.gameObject.SetActive(phase>=.64f);result.position=player.position+V(0,.045f,0);TintReferenceRing(result,hit?Red:Aqua);
            };
        }

        Action<float> CausalTraversalReference()
        {
            if(!Second)return CausalMountedTravelReference();
            const float roof=1.4f;
            var stone=new Color32(147,138,118,255);
            Floor("Lower courtyard establishes the gap",0,0,10,8,-1,Slate);
            Floor("Departure rooftop",-2.4f,0,3.2f,3,roof,stone);
            Floor("Landing rooftop",2.4f,0,3.2f,3,roof,stone);
            for(int side=0;side<2;side++)
            {
                float x=side==0?-2.4f:2.4f;
                Block("Masonry beneath the rooftop",V(x,.18f,0),V(3.2f,2.2f,3),stone);
                for(int j=0;j<7;j++)
                    Bar("Visible roof paving joint",V(x-1.55f,.0f+roof+.018f,-1.25f+j*.4f),V(x+1.55f,roof+.018f,-1.25f+j*.4f),.018f,Slate);
            }
            Attach("tower",Group("Distant castle roof context",V(3.2f,-1,3.5f)),V(1.5f,4.5f,1.5f),true);
            var player=Pawn("Walk command then jump command",V(-3.4f,roof+.02f,0),Gold);
            var rig=walkthroughActors[walkthroughActors.Count-1];rig.FixedFacing=true;
            player.rotation=Quaternion.Euler(0,90,0);
            var start=Ring("Takeoff boundary",V(-.98f,roof+.03f,0),.32f,Gold);
            var landing=Ring("Feet touch the destination roof",V(1.08f,roof+.03f,0),.34f,Aqua);
            FrameCamera(V(4.8f,5.4f,-9),V(0,1.4f,0),3.5f);
            return t=>
            {
                float jump=Range(t,.46f,.76f);
                float x=Mathf.Lerp(-3.4f,-.98f,Range(t,.04f,.24f));
                if(t>=.46f)x=Mathf.Lerp(-.98f,1.08f,jump)+1.8f*Range(t,.80f,.98f);
                float lift=1.2f*4*jump*(1-jump);
                player.position=V(x,roof+.02f+lift,0);
                bool airborne=t>.46f&&t<.76f;
                rig.GroundHeight=airborne?(Func<Vector3,float>)null:point=>roof+.02f;
                rig.Cast=airborne?.35f*Mathf.Sin(jump*Mathf.PI):0;
                start.gameObject.SetActive(t>=.2f&&t<.76f);
                TintReferenceRing(start,t<.46f?Red:Gold);
                landing.gameObject.SetActive(t>=.76f);
            };
        }

        Action<float> CausalStreamingReference()
        {
            FrameCamera(V(5,9,-12),V(0,.1f,0),4.1f);
            var cells=new Transform[7];var counters=new Transform[7];var rocks=new Transform[7];
            for(int i=0;i<7;i++) {
                float x=-4.2f+i*1.4f;
                cells[i]=Block("Prepared data region "+i,V(x,.02f,0),V(1.3f,.12f,2.5f),Slate);
                counters[i]=Block("One illustrative resident region "+i,V(-3.9f+i*.34f,.12f,2.0f),V(.24f,.2f,.4f),Aqua);
                rocks[i]=Group("Landscape object from region "+i,V(x,.12f,.8f));
                Attach("rock",rocks[i],V(.48f,.45f,.45f),true);
            }
            var player=Pawn("Same traveler route",V(-3.8f,.15f,-.3f),Gold);
            var bounds=Ring("Prepared neighborhood",V(-3.8f,.17f,0),1.55f,Aqua);
            var warning=Ring("Arrived before the next region was ready",V(0,.20f,-.3f),.35f,Red);
            Route(Paper,V(-4,.14f,-.3f),V(4,.14f,-.3f));
            return t=>{
                bool all=!Second&&t<.32f;bool late=!Second&&t>=.32f&&t<.76f;
                float motion=Second?Range(t,.08f,.72f):late?Range(t,.35f,.70f):Range(t,.78f,.97f);
                float x=Mathf.Lerp(-3.8f,3.8f,motion);player.position=V(x,.15f,-.3f);
                int cell=Mathf.Clamp(Mathf.RoundToInt((x+4.2f)/1.4f),0,6);int loaded=0;
                float local=(x+4.9f)/1.4f;bool lag=late&&(local-Mathf.Floor(local))<.38f;
                warning.gameObject.SetActive(lag);warning.position=V(x,.20f,-.3f);
                bounds.gameObject.SetActive(!all&&!late);bounds.position=V(x,.17f,0);
                for(int i=0;i<7;i++) {
                    bool resident=all||(late?i==Mathf.Max(0,cell-(lag?1:0)):Mathf.Abs(i-cell)<=1);
                    if(resident)loaded++;
                    Tint(cells[i],i==cell?Gold:resident?Aqua:Slate);
                    // The second shot separates the data diagram from the continuously visible landscape.
                    rocks[i].gameObject.SetActive(Second||resident);
                }
                for(int i=0;i<7;i++)counters[i].gameObject.SetActive(i<loaded);
            };
        }

        Action<float> CausalFaceReference()
        {
            var original=FaceLayersV8();
            var oldArrows=new List<GameObject>();
            foreach(Transform child in stage)if(child.name=="Surface normal direction")oldArrows.Add(child.gameObject);
            var left=stage.Find("Color texture only");var right=stage.Find("Same color with normal map");
            var normal=right.Find("Identical face surface").GetComponent<Renderer>().sharedMaterial;
            var light=stage.Find("Key light").GetComponent<Light>();
            var sameLeft=FaceNormalArrowV8(left,false,Aqua,-.012f);
            var sameRight=FaceNormalArrowV8(right,false,Aqua,-.012f);
            var changedRight=FaceNormalArrowV8(right,true,Gold,-.012f);
            string[] names={"Color texture sample","Scar placement mask sample","Tangent-space normal sample"};
            // The default table crosses the texture cards at y=-.07 and hides their lower half.
            // This face comparison needs an unobstructed display, not a floor under the heads.
            stage.Find("Model table").gameObject.SetActive(false);
            foreach(string name in names) {
                stage.Find(name).localPosition+=V(0,.12f,0);
                stage.Find(name+" frame").localPosition+=V(0,.12f,0);
            }
            return t=>{
                original(0);foreach(var item in oldArrows)item.SetActive(false);
                float strength=Second?Range(t,.22f,.30f):0;
                normal.SetFloat("_BumpScale",strength);
                float sweep=Second?Range(t,.40f,.92f):Range(t,.72f,.95f);
                light.transform.rotation=Quaternion.LookRotation(V(Mathf.Lerp(-.88f,.88f,sweep),-.38f,.81f));
                sameLeft.SetActive(!Second||t<.40f);sameRight.SetActive(!Second||t<.22f);
                changedRight.SetActive(Second&&t>=.22f&&t<.40f);
                for(int i=0;i<3;i++) {
                    bool show=Second&&t>=.06f+i*.08f;
                    stage.Find(names[i]).gameObject.SetActive(show);stage.Find(names[i]+" frame").gameObject.SetActive(show);
                }
            };
        }

        Action<float> CausalBlessingCurve()
        {
            var prior=ObservedProgressCurve();
            var before=new List<Transform>();var after=new List<Transform>();
            foreach(Transform child in stage) {
                if(child.name=="Schematic earlier balance")before.Add(child);
                if(child.name=="Schematic adjusted balance")after.Add(child);
            }
            return t=>{
                prior(t);FrameCamera(V(.5f,5.1f,-8.5f),V(.0f,1.05f,.21f),3.85f);
                for(int i=0;i<after.Count;i++) {
                    float reveal=Range(t,.20f+.076f*i,.32f+.086f*i);
                    float level=(i+1f)/after.Count;
                    // Qualitative only: early boost, slower later increments, and a slightly higher maximum.
                    float height=Mathf.Lerp(.04f,2.25f*Mathf.Sqrt(level),reveal);
                    after[i].localScale=V(.27f,height,.41f);
                    after[i].localPosition=V(-3.25f+i*1.12f,height/2,.75f);
                    before[i].localScale=V(.27f,before[i].localScale.y,.41f);
                    before[i].localPosition=V(-3.63f+i*1.12f,before[i].localScale.y/2,.75f);
                    bool early=Second&&t<.77f&&i<3;
                    bool last=Second&&t>=.77f&&i==after.Count-1;
                    Tint(after[i],early||last?Gold:Aqua);Tint(before[i],early||last?Gold:Paper);
                }
            };
        }
    }
}
