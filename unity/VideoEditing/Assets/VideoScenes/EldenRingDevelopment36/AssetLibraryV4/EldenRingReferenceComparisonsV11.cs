using System;
using System.Collections.Generic;
using UnityEngine;

namespace Yamyam.EldenRingLibraryLessons
{
    public sealed partial class PrincipleDemo
    {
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
            if(!Second)return ObservedTraversal20();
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
                prior(t);FrameCamera(V(.5f,5.1f,-8.5f),V(.0f,.74f,.21f),3.52f);
                for(int i=0;i<after.Count;i++) {
                    float reveal=Range(t,.20f+.076f*i,.32f+.086f*i);
                    float level=(i+1f)/after.Count;
                    // Qualitative only: early boost, slower later increments, and a slightly higher maximum.
                    float height=Mathf.Lerp(.04f,2.25f*Mathf.Sqrt(level),reveal);
                    after[i].localScale=V(.46f,height,.41f);
                    after[i].localPosition=V(-3.44f+i*1.12f,height/2,1.27f);
                    bool early=Second&&t<.77f&&i<3;
                    bool last=Second&&t>=.77f&&i==after.Count-1;
                    Tint(after[i],early||last?Gold:Aqua);Tint(before[i],early||last?Gold:Paper);
                }
            };
        }
    }
}
