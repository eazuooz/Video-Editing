using System;
using UnityEngine;

namespace Yamyam.EldenRingLibraryLessons
{
    public sealed partial class PrincipleDemo
    {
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
