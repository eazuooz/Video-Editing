using System;
using UnityEngine;

namespace Yamyam.EldenRingLibraryLessons
{
    public sealed partial class PrincipleDemo
    {
        Action<float> CausalLightVisibilityReference()
        {
            Floor("Same surface for a visibility experiment",0,0,10,7,0,PathStone11);
            var pillar=Block("Only moving light blocker",V(-.5f,1.0f,.2f),V(1.25f,2.0f,1.25f),WallStone11);
            pillar.gameObject.layer=SurfaceLayer;
            Vector3 light=V(-3.5f,4.8f,-1.6f);
            Orb("Fixed illustrative light",light,.44f,Gold);
            var guide=ObservedRig("Observer stands clear of the sample grid",V(-3.6f,.03f,1.7f),Aqua);
            guide.FixedFacing=true;
            const int nx=9,nz=7;
            var tiles=new Transform[nx*nz];var rays=new Transform[nx*nz];var points=new Vector3[nx*nz];
            for(int x=0;x<nx;x++)for(int z=0;z<nz;z++){
                int i=x*nz+z;points[i]=V(-1.6f+x*.50f,.07f,-.7f+z*.50f);
                tiles[i]=Block("Actual checked sample "+i,points[i],V(.45f,.025f,.45f),Paper);
                rays[i]=Bar("Point toward fixed light "+i,points[i],light,.036f,Gold);
            }
            FrameCamera(V(6.3f,7.3f,-10),V(0,1.25f,.4f),5.1f);
            return t=>{
                float move=Second?Range(t,.30f,.78f):Range(t,.16f,.42f);
                pillar.position=Second?V(Mathf.Lerp(-.5f,1.4f,move),1,.2f):V(Mathf.Lerp(-3.6f,-.5f,move),1,.2f);
                Physics.SyncTransforms();
                int current=Mathf.Min(nx*nz-1,Mathf.FloorToInt(Range(t,.46f,.95f)*(nx*nz)));
                for(int i=0;i<points.Length;i++){
                    Vector3 vector=light-points[i];
                    bool blocked=Physics.Raycast(points[i],vector.normalized,out RaycastHit hit,vector.magnitude,1<<SurfaceLayer);
                    bool checkedNow=Second||i<=current;
                    Tint(tiles[i],checkedNow?(blocked?Slate:Paper):new Color32(90,100,110,255));
                    bool single=i==31&&t<.46f;
                    rays[i].gameObject.SetActive(single||(!Second&&i==current&&t>=.46f)||(Second&&i%7==3));
                    Segment(rays[i],points[i],blocked?hit.point:light,.036f);
                    Tint(rays[i],blocked?Red:Gold);
                }
                guide.Cast=.15f;
            };
        }

        Action<float> CausalAcousticsReference()
        {
            Floor("One level walking surface",0,0,12,6,0,PathStone11);
            var roof=Block("Enclosed ceiling",V(-3,2.5f,1),V(5.5f,.2f,3.5f),WallStone11);
            var wall=Block("Reflecting rear wall",V(-3,1.2f,2.5f),V(5.5f,2.4f,.2f),WallStone11);
            var endwall=Block("Enclosed end wall",V(-5.8f,1.2f,1),V(.2f,2.4f,3),WallStone11);
            var actor=ObservedRig("Same footstep source crosses space",V(-4,.03f,0),Gold);
            var waves=new Transform[4];
            for(int i=0;i<4;i++)waves[i]=Ring("Direct then delayed sound "+i,V(0,.06f,0),.35f,i==0?Gold:Aqua);
            var bounce=Bar("Delayed path from wall",V(-3,.2f,0),V(-3,1,2.4f),.06f,Aqua);
            FrameCamera(V(5.3f,7,-11),V(-.3f,1,.4f),5.0f);
            return t=>{
                bool listeningReplay=!Second&&t>=.78f;
                bool enclosed=Second||(listeningReplay?t>=.90f:t>=.51f);
                roof.gameObject.SetActive(enclosed);wall.gameObject.SetActive(enclosed);endwall.gameObject.SetActive(enclosed);
                float u=Second?Range(t,.08f,.90f):(listeningReplay?(t<.90f?Range(t,.78f,.89f):Range(t,.90f,1f)):(t<.50f?Range(t,.05f,.43f):Range(t,.56f,.77f)));
                float x=Second?Mathf.Lerp(-4.8f,4.5f,u):Mathf.Lerp(-4.8f,-1.2f,u);
                actor.Root.position=V(x,.03f,0);bool wet=enclosed&&x<-.2f;
                float step=Mathf.Repeat(u*(Second?6:3),1);
                for(int i=0;i<4;i++){
                    float phase=step-i*.15f;
                    waves[i].gameObject.SetActive(u>0&&u<1&&phase>=0&&phase<.42f&&(i==0||wet));
                    waves[i].position=actor.Root.position+V(i*.2f,.04f,i*.25f);
                    waves[i].localScale=Vector3.one*(.4f+phase*.9f);
                }
                bounce.gameObject.SetActive(wet&&u>0&&u<1);
                Segment(bounce,actor.Root.position+V(0,.25f,0),V(x,1,2.4f),.06f);
            };
        }

        Action<float> CausalFestivalRecordingReference()
        {
            Floor("Recording and imagined gathering",0,0,12,7,0,PathStone11);
            GroundGate("Warriors prepare to leave",V(3.5f,0,2.4f),2.4f,2.7f,WallStone11);
            var singers=new WalkthroughActor[3];var horns=new Transform[3];var mouths=new Transform[3];
            var warriors=new WalkthroughActor[3];
            for(int i=0;i<3;i++){
                singers[i]=ObservedRig("Brass player invited to sing "+i,V(-4+i*1.15f,.03f,-.7f),Aqua);
                singers[i].FixedFacing=true;horns[i]=Group("Illustrative brass instrument "+i,V(-4+i*1.15f,1.1f,-1.05f));
                Bar("Brass tube",V(-4+i*1.15f,1.15f,-.9f),V(-4+i*1.15f,1.15f,-1.6f),.13f,Gold).SetParent(horns[i],true);
                var bell=Shape(PrimitiveType.Cylinder,"Brass bell",V(-4+i*1.15f,1.15f,-1.65f),V(.35f,.08f,.35f),Gold);bell.rotation=Quaternion.Euler(90,0,0);bell.SetParent(horns[i],true);
                mouths[i]=Orb("Singing role cue "+i,V(-4+i*1.15f,1.65f,-.85f),.15f,Aqua);
                warriors[i]=ObservedRig("Gathering soldier "+i,V(2.0f+i*.95f,.03f,.3f+i*.3f),i==1?Red:Gold);
                ObservedHandTool(warriors[i],Paper,.8f+i*.14f);
            }
            var connect=Bar("Chosen recording belongs to this gathering",V(-1.2f,.3f,-.9f),V(1.7f,.3f,.3f),.09f,Aqua);
            FrameCamera(V(3.0f,6.6f,-11),V(0,1,.2f),4.9f);
            return t=>{
                bool singing=Second&&t>=.45f;
                connect.gameObject.SetActive(Second&&t>=.72f);
                for(int i=0;i<3;i++){
                    singers[i].Root.gameObject.SetActive(Second);horns[i].gameObject.SetActive(Second);
                    horns[i].position=V(-4+i*1.15f,singing?.30f:1.1f,-1.05f);
                    singers[i].Cast=singing?.22f+.10f*Mathf.Sin(t*18+i):.72f;
                    mouths[i].gameObject.SetActive(singing);mouths[i].localScale=Vector3.one*(.13f+.03f*Mathf.Sin(t*18+i));
                    warriors[i].Root.position=Vector3.Lerp(V(2.0f+i*.95f,.03f,-2.0f+i*.3f),V(2.0f+i*.95f,.03f,.3f+i*.3f),Second?1:Range(t,.05f,.74f));
                    warriors[i].Cast=.15f;
                }
            };
        }

        Action<float> CausalSurfaceMarkReference()
        {
            Floor("Snow-like ground with visible seams",0,0,9,7,0,Paper);
            for(int i=0;i<9;i++)Block("Stable surface seam "+i,V(-4+i,.025f,0),V(.025f,.015f,7),Slate);
            GroundGate("Fixed background reference",V(2.5f,0,2.3f),2,2.4f,WallStone11);
            var actor=Pawn("Player moves past the mark",V(-3,.03f,-1.4f),Gold);
            Vector3 target=V(-.7f,.055f,.2f);var patch=Group("Same abstract red surface mark",target);
            for(int i=0;i<5;i++){
                var spot=Shape(PrimitiveType.Sphere,"Mark lobe "+i,target+V((i%3)*.22f-.2f,0,(i/3)*.23f-.1f),V(.5f,.025f,.37f),Red);
                spot.SetParent(patch,true);
            }
            var fixedRing=Ring("Unchanged place on the ground",target+V(0,.008f,0),.7f,Aqua);
            var rayLine=Bar("Surface reconstruction direction",target+V(0,2.4f,0),target,.05f,Gold);
            FrameCamera(V(-5,5.5f,-8),V(0,.6f,.2f),4.2f);
            Vector3 originalScreen=view.WorldToViewportPoint(target);
            var plane=new Plane(Vector3.up,target);
            return t=>{
                float turn=Range(t,.12f,.90f);
                FrameCamera(V(Mathf.Lerp(-5,5,turn),5.5f,-8),V(0,.6f,.2f),4.2f);
                actor.position=V(Mathf.Lerp(-3,2.5f,Range(t,.04f,.86f)),.03f,-1.4f);
                if(!Second){
                    Ray screenRay=view.ViewportPointToRay(originalScreen);
                    if(plane.Raycast(screenRay,out float distance))patch.position=screenRay.GetPoint(distance);
                } else patch.position=target;
                rayLine.gameObject.SetActive(Second&&t>.18f&&t<.62f);
                Vector3 vp=view.WorldToViewportPoint(target);Ray actual=view.ViewportPointToRay(vp);
                Segment(rayLine,target-actual.direction*2.5f,target,.05f);
                fixedRing.gameObject.SetActive(true);
            };
        }

        Action<float> CausalTacticsReference()
        {
            Floor("Same test court for both tactics",0,0,10.5f,6.5f,0,FieldGrass11);
            Floor("Unchanged route",0,0,9.8f,3.5f,.02f,PathStone11);
            GroundGate("Fixed arena landmark",V(1.7f,.03f,3.1f),2.8f,2.4f,WallStone11);
            var player=ObservedRig("Player chooses an approach",V(-3.8f,.035f,-.8f),Gold);
            var enemy=ObservedRig("Same stationary opponent",V(2.35f,.035f,.65f),Red);
            enemy.Root.localScale=Vector3.one*1.32f;
            player.FixedFacing=enemy.FixedFacing=true;
            ObservedHandTool(player,Second?Blue:Paper,Second?.65f:.95f);
            var bolt=Orb("Illustrative projectile",Vector3.zero,.30f,Blue);
            var hit=Ring("Projectile reaches opponent",V(2.35f,.07f,.65f),.70f,Blue);
            var near=Ring("Close approach position",V(1.18f,.07f,.30f),.42f,Gold);
            var far=Ring("Ranged approach position",V(-2.45f,.07f,-.52f),.50f,Blue);
            // Both demonstrations use exactly the same framing and fixed enemy.
            FrameCamera(V(1.4f,5.8f,-10),V(-.25f,1.05f,.45f),4.35f);
            return t=>{
                Vector3 end=Second?V(-2.45f,.035f,-.52f):V(1.18f,.035f,.30f);
                player.Root.position=Vector3.Lerp(V(-3.8f,.035f,-.8f),end,Range(t,.04f,.43f));
                player.Root.rotation=Quaternion.LookRotation(enemy.Root.position-player.Root.position);
                enemy.Root.rotation=Quaternion.LookRotation(player.Root.position-enemy.Root.position);
                player.Cast=Range(t,.43f,.61f)*(1-Range(t,.78f,.94f));
                enemy.Cast=.15f;
                near.gameObject.SetActive(!Second&&t>.40f);far.gameObject.SetActive(Second&&t>.40f);
                bolt.gameObject.SetActive(Second&&t>=.59f&&t<.83f);
                bolt.position=Vector3.Lerp(player.Root.position+V(.28f,1.2f,0),enemy.Root.position+V(0,1.05f,0),Range(t,.59f,.83f));
                hit.gameObject.SetActive(Second&&t>=.83f);
            };
        }

        Action<float> CausalLandmarkHierarchyReference()
        {
            view.backgroundColor=ClearSky11;
            Floor("Continuous route with successive clues",0,3,20,30,0,FieldGrass11);
            Stone11("tower",V(1,0,15),V(3.2f,6,3));
            var chapel=Group("Middle distance chapel",V(-2.3f,0,4));
            Block("Chapel left front",V(-.9f,1.2f,-1),V(.8f,2.4f,.3f),WallStone11,chapel);
            Block("Chapel right front",V(.9f,1.2f,-1),V(.8f,2.4f,.3f),WallStone11,chapel);
            Block("Chapel lintel",V(0,2.15f,-1),V(1.8f,.5f,.3f),WallStone11,chapel);
            Block("Left chapel wall",V(-1.2f,1.2f,.2f),V(.3f,2.4f,2.4f),WallStone11,chapel);
            Block("Right chapel wall",V(1.2f,1.2f,.2f),V(.3f,2.4f,2.4f),WallStone11,chapel);
            Block("Dark floor inside doorway",V(0,.02f,0),V(2.3f,.04f,2.4f),Slate,chapel);
            var roof=Block("Recognizable sloped chapel roof",V(0,2.65f,.2f),V(2.8f,.25f,2.8f),new Color(.32f,.28f,.25f),chapel);
            roof.localRotation=Quaternion.Euler(0,0,12);
            Stone11("rock",V(-2.5f,0,-1.6f),V(3,3.4f,2.4f));
            var player=Pawn("Traveler discovers nearer options",V(.8f,.025f,-7),Gold);
            var far=Ring("Far castle silhouette",V(1,.06f,14),1.5f,Aqua);
            var middle=Ring("Middle chapel",V(-2.3f,.06f,4),1.5f,Gold);
            var door=Ring("Doorway becomes the close clue",V(-2.3f,.06f,2.9f),.5f,Aqua);
            return t=>{
                var p=TwoLegRoute20(V(.8f,.025f,-7),V(1,.025f,.4f),V(-1.4f,.025f,1.8f),Range(t,.05f,.94f),.55f);
                player.position=p;
                far.gameObject.SetActive(t<.40f);middle.gameObject.SetActive(t>=.40f&&t<.72f);door.gameObject.SetActive(t>=.72f);
                FollowObserver11(p,V(1.2f,2.3f,-3.7f),Vector3.Lerp(V(1,2.4f,15),V(-2.3f,1.1f,3),Range(t,.40f,.85f)),57);
            };
        }

        Action<float> CausalMountedTravelReference()
        {
            Floor("Same start and destination on the field",0,0,12,7,0,FieldGrass11);
            Floor("Unchanged travel route",0,0,11,1.5f,.01f,PathStone11);
            Stone11("tower",V(5,0,2),V(1.6f,3,1.6f));
            var foot=Pawn("Traveler before mounting",V(-4.8f,.025f,0),Gold);
            var rider=Pawn("Same traveler on mount",V(-3.47f,.45f,0),Gold);rider.localScale=Vector3.one*.82f;
            var riding=walkthroughActors[walkthroughActors.Count-1];riding.FixedFacing=true;rider.rotation=Quaternion.Euler(0,90,0);
            var horse=Group("Articulated mount",V(-3.2f,.025f,0));var pose=ArticulatedMount20(horse);
            riding.AfterPose=()=>{
                for(int side=0;side<2;side++){
                    float sign=side==0?-1:1;
                    PoseLimb(riding.Legs[side],rider.TransformPoint(V(sign*.39f,.51f,.22f)),rider.forward);
                    PoseLimb(riding.Arms[side],rider.TransformPoint(V(sign*.22f,1.06f,.62f)),-rider.up);
                }
                foreach(var part in riding.Parts)part.Source.BakeMesh(part.PosedMesh,false);
            };
            Ring("Fixed beginning",V(-4.8f,.05f,0),.4f,Aqua);Ring("Fixed destination",V(4.8f,.05f,0),.45f,Gold);
            FrameCamera(V(2.8f,5,-9),V(0,.7f,0),4.3f);
            return t=>{
                bool mounted=t>=.30f;foot.gameObject.SetActive(!mounted);rider.gameObject.SetActive(mounted);horse.gameObject.SetActive(t>=.27f);
                foot.position=V(Mathf.Lerp(-4.8f,-3.2f,Range(t,.04f,.25f)),.025f,0);
                float move=Range(t,.36f,.88f),phase=move*Mathf.PI*20,strength=Range(t,.36f,.43f)*(1-Range(t,.83f,.89f));
                float x=Mathf.Lerp(-3.2f,4.8f,move),bounce=.07f*Mathf.Abs(Mathf.Sin(phase))*strength;
                horse.position=V(x,.025f+bounce,0);pose(phase,strength);
                rider.position=V(x-.27f,.43f+bounce,0);riding.Cast=.26f;
            };
        }

        Action<float> CausalEncounterReference()
        {
            view.backgroundColor=ClearSky11;
            Floor("Unchanged encounter ground",0,1,12,11,0,FieldGrass11);
            var hero=Pawn("Same approaching player",V(0,.025f,-3.5f),Aqua);
            var enemy=Pawn("Same opponent and position",V(0,.025f,3.2f),Red);
            enemy.localScale=Vector3.one*1.45f;
            var sides=new[]{Block("Left boundary added",V(-3,1.1f,.4f),V(3.4f,2.2f,.6f),WallStone11),
                Block("Right boundary added",V(3,1.1f,.4f),V(3.4f,2.2f,.6f),WallStone11)};
            var outer=Bar("Open approach",V(0,.08f,-3.5f),V(-3,.08f,.8f),.08f,Aqua);
            var inner=Bar("Approach through gate",V(0,.08f,-3.5f),V(0,.08f,2),.08f,Gold);
            Ring("Enemy stays here",V(0,.05f,3.2f),.85f,Red);
            FrameCamera(V(5.8f,7.8f,-10),V(0,1.2f,.5f),5.1f);
            return t=>{
                bool enclosed=t>=.52f;
                float route=enclosed?Range(t,.60f,.96f):Range(t,.04f,.43f);
                foreach(var wall in sides)wall.gameObject.SetActive(enclosed);
                outer.gameObject.SetActive(!enclosed);inner.gameObject.SetActive(enclosed);
                // A visible return to the same starting point precedes the boundary change.
                if(t>=.43f&&t<.52f)hero.position=Vector3.Lerp(V(-3,.025f,2),V(0,.025f,-3.5f),Range(t,.43f,.51f));
                else hero.position=enclosed?Vector3.Lerp(V(0,.025f,-3.5f),V(0,.025f,2),route):
                    TwoLegRoute20(V(0,.025f,-3.5f),V(-3,.025f,.3f),V(-3,.025f,2),route,.65f);
            };
        }

        Action<float> CausalDiscoveryReference()
        {
            Floor("One world two discovery orders",0,1,11,8,0,FieldGrass11);
            var left=V(-3,.025f,1);var right=V(3,.025f,1);
            Stone11("tower",left+V(0,0,1.2f),V(1.3f,2.3f,1.3f));
            GroundGate("Second clue location",right+V(0,0,1.2f),1.8f,2.1f,WallStone11);
            var a=Pawn("Left first explorer",V(-.3f,.025f,-2),Aqua);
            var b=Pawn("Right first explorer",V(.3f,.025f,-2),Gold);
            var memories=new Transform[4];
            for(int i=0;i<4;i++)memories[i]=Orb("Discovered clue in order "+i,V(-1.7f+(i%2)*1.2f,.25f,-3.0f-(i/2)*.5f),.3f,Slate);
            Route(Aqua,V(-.3f,.06f,-2),left+V(0,.04f,-.3f),right+V(0,.04f,-.3f));
            Route(Gold,V(.3f,.06f,-2),right+V(0,.04f,.3f),left+V(0,.04f,.3f));
            FrameCamera(V(4.4f,7,-10),V(0,.6f,0),4.3f);
            return t=>{
                float u=Range(t,.06f,.91f);
                a.position=TwoLegRoute20(V(-.3f,.025f,-2),left+V(0,0,-.3f),right+V(0,0,-.3f),u,.42f);
                b.position=TwoLegRoute20(V(.3f,.025f,-2),right+V(0,0,.3f),left+V(0,0,.3f),u,.42f);
                // Two separate rows retain the order instead of implying a different world history.
                for(int i=0;i<4;i++){
                    bool known=u>=(i%2==0?.42f:.95f);
                    Tint(memories[i],known?((i==0||i==3)?Aqua:Gold):Slate);
                    memories[i].localScale=Vector3.one*(known?.3f:.13f);
                }
            };
        }

        Action<float> CausalBalanceReference()
        {
            Floor("Matched attack test lanes",0,0,10,7,0,Slate);
            var attackers=new WalkthroughActor[2];var targets=new Transform[2];var bars=new Transform[2];var flashes=new Transform[2];
            for(int i=0;i<2;i++){
                float z=i==0?-1.5f:1.5f;
                attackers[i]=ObservedRig("Same attack "+i,V(-2,.025f,z),Gold);attackers[i].FixedFacing=true;
                attackers[i].Root.rotation=Quaternion.Euler(0,90,0);ObservedHandTool(attackers[i],Paper,.9f);
                targets[i]=Pawn(i==0?"Player target":"Monster target",V(1,.025f,z),i==0?Aqua:Red);
                targets[i].rotation=Quaternion.Euler(0,-90,0);
                bars[i]=Block("Illustrative damage only not game data "+i,V(2.9f,.3f,z),V(1.4f,.25f,.4f),i==0?Aqua:Red);
                flashes[i]=Orb("Contact "+i,V(.65f,1,z),.3f,Gold);
                Route(Paper,V(-2,.04f,z),V(.1f,.04f,z));
            }
            FrameCamera(V(4,6.5f,-10),V(.2f,.7f,0),4.1f);
            return t=>{
                bool adjusted=t>=.50f;float u=adjusted?Range(t,.56f,.94f):Range(t,.04f,.40f);
                for(int i=0;i<2;i++){
                    float z=i==0?-1.5f:1.5f;
                    attackers[i].Root.position=V(Mathf.Lerp(-2,-.1f,Range(u,0,.5f)),.025f,z);
                    attackers[i].Cast=Range(u,.28f,.6f)*(1-Range(u,.72f,1));
                    flashes[i].gameObject.SetActive(u>.59f&&u<.75f);
                    // Common adjustment changes both; separated adjustment changes the player target only.
                    float damage=adjusted&&(!Second||i==0)?.55f:1;
                    bars[i].localScale=V(1.4f*(u>.60f?damage:1),.25f,.4f);
                    bars[i].position=V(2.2f+bars[i].localScale.x*.5f,.3f,z);
                }
            };
        }
    }
}
