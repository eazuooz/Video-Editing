using System;
using UnityEngine;

namespace Yamyam.EldenRingLibraryLessons
{
    public sealed partial class PrincipleDemo
    {
        // New review revision. Old captured media and the former scene methods remain available.
        Action<float> ReviewDetour19()
        {
            Floor("Persistent exploration field",0,1,13,10,0,FieldGrass11);
            var foe=Pawn("Same strong enemy",V(0,.025f,1),Red);foe.localScale=Vector3.one*1.5f;
            var hero=Pawn("Player chooses when to fight",V(0,.025f,-3),Gold);
            GroundGate("Left cave entrance",V(-4,0,2),1.5f,1.8f,WallStone11);
            Stone11("tower",V(4,0,2.6f),V(1.5f,2.5f,1.5f));
            var walls=new[]{Block("Initially closed left route",V(-3,1,-.5f),V(4.5f,2,.5f),Paper),Block("Initially closed right route",V(3,1,-.5f),V(4.5f,2,.5f),Paper)};
            var left=Ring("Cave reached",V(-4,.07f,1.1f),.5f,Aqua);
            var right=Ring("Building reached",V(4,.07f,1.1f),.5f,Aqua);
            Route(Gold,V(0,.06f,-3),V(-4,.06f,-1.6f),V(-4,.06f,1.1f));
            Route(Aqua,V(0,.06f,-3),V(4,.06f,-1.6f),V(4,.06f,1.1f));
            FrameCamera(V(3.2f,8,-11),V(0,.7f,.1f),5.0f);
            return t=>{
                float open=Second?1:Range(t,.29f,.43f);
                walls[0].position=V(-3,1+open*5,-.5f);walls[1].position=V(3,1+open*5,-.5f);
                walls[0].gameObject.SetActive(open<.99f);walls[1].gameObject.SetActive(open<.99f);
                if(!Second)hero.position=t<.29f?Vector3.Lerp(V(0,.025f,-3),V(0,.025f,-1.3f),Range(t,.04f,.24f)):
                    TwoLegRoute20(V(0,.025f,-1.3f),V(-4,.025f,-1.6f),V(-4,.025f,1.1f),Range(t,.44f,.88f),.5f);
                else if(t<.46f)hero.position=TwoLegRoute20(V(0,.025f,-3),V(-4,.025f,-1.6f),V(-4,.025f,1.1f),Range(t,.04f,.40f),.5f);
                else if(t<.59f)hero.position=Vector3.Lerp(V(-4,.025f,1.1f),V(0,.025f,-3),Range(t,.46f,.59f));
                else hero.position=TwoLegRoute20(V(0,.025f,-3),V(4,.025f,-1.6f),V(4,.025f,1.1f),Range(t,.60f,.92f),.5f);
                left.gameObject.SetActive(Vector3.Distance(hero.position,V(-4,.025f,1.1f))<.55f||Second&&t>.40f);
                right.gameObject.SetActive(Second&&t>.90f);
            };
        }

        Action<float> ReviewDiscovery22()
        {
            Floor("Same world opposite discovery orders",0,1,11,8,0,FieldGrass11);
            var left=V(-3,.025f,1);var right=V(3,.025f,1);
            GroundGate("Left ruins",left+V(0,0,1.2f),1.8f,2.1f,WallStone11);
            Stone11("tower",right+V(0,0,1.2f),V(1.3f,2.3f,1.3f));
            var a=Pawn("Yellow visits left first",V(-.3f,.025f,-2),Gold);
            var b=Pawn("Blue visits right first",V(.3f,.025f,-2),Aqua);
            Route(Gold,V(-.3f,.06f,-2),left+V(0,.04f,-.3f),right+V(0,.04f,-.3f));
            Route(Aqua,V(.3f,.06f,-2),right+V(0,.04f,.3f),left+V(0,.04f,.3f));
            // Two ordered rows encode location, while route/actor colors encode the player.
            var memories=new Transform[4];
            for(int i=0;i<4;i++){
                bool ruins=i==0||i==3;float x=-1.7f+(i%2)*1.2f,z=-3.0f-(i/2)*.55f;
                memories[i]=Block(ruins?"Discovered ruins":"Discovered tower",V(x,.17f,z),ruins?V(.42f,.18f,.28f):V(.20f,.48f,.20f),Paper);
            }
            FrameCamera(V(4.4f,7,-10),V(0,.6f,0),4.3f);
            return t=>{
                float u=Second?Mathf.Lerp(.42f,1,Range(t,.06f,.91f)):Mathf.Lerp(0,.42f,Range(t,.06f,.78f));
                a.position=TwoLegRoute20(V(-.3f,.025f,-2),left+V(0,0,-.3f),right+V(0,0,-.3f),u,.42f);
                b.position=TwoLegRoute20(V(.3f,.025f,-2),right+V(0,0,.3f),left+V(0,0,.3f),u,.42f);
                for(int i=0;i<4;i++){
                    memories[i].gameObject.SetActive(u>=(i%2==0?.419f:.95f));
                    Tint(memories[i],i<2?Gold:Aqua);
                }
            };
        }

        Action<float> ReviewCommunication23()
        {
            var prior=CausalHandoff(false);
            if(!Second)return prior;
            var author=Block("Author change record",V(-3.5f,.2f,-2.4f),V(.9f,.2f,.7f),Gold);
            var checks=new[]{Block("Movement reviewer",V(2.8f,.2f,-2.6f),V(.9f,.2f,.7f),Slate),Block("Camera reviewer",V(3.6f,.2f,-1.7f),V(.9f,.2f,.7f),Slate)};
            var message=Orb("Same wall change shared",author.position+V(0,.3f,0),.25f,Gold);
            var shared=Ring("Discuss same changed gap",V(0,.08f,0),1.35f,Gold);
            return t=>{
                prior(t<.43f?Mathf.Lerp(.12f,.38f,Range(t,.05f,.20f)):Mathf.Lerp(.38f,.99f,Range(t,.43f,.96f)));
                message.position=t<.26f?Vector3.Lerp(author.position+V(0,.3f,0),checks[0].position+V(0,.3f,0),Range(t,.08f,.25f)):
                    Vector3.Lerp(checks[0].position+V(0,.3f,0),checks[1].position+V(0,.3f,0),Range(t,.27f,.40f));
                Tint(checks[0],t>.25f?Aqua:Slate);Tint(checks[1],t>.40f?Aqua:Slate);
                shared.gameObject.SetActive(t>.26f&&t<.50f);message.gameObject.SetActive(t<.43f);
            };
        }

        Action<float> ReviewExperience25()
        {
            // The retained failed/successful gap diagram is the visible experience, not a statistic.
            return CausalExperience();
        }

        Action<float> ReviewDecal29()
        {
            Floor("Decal receiving ground",0,0,11,8,0,Paper);
            // A fixed library rock gives the viewer a real world-space landmark:
            // both it and the ground mark stay put while the illustrative camera moves.
            Stone11("rock",V(3.5f,0,1.9f),V(1.25f,1.1f,1.3f));
            FrameCamera(V(6.5f,7.5f,-10),V(-.4f,.6f,0),4.9f);
            for(int i=-5;i<=5;i++)Bar("Ground grid X "+i,V(i,.012f,-3.5f),V(i,.012f,3.5f),.014f,Slate);
            for(int i=-3;i<=3;i++)Bar("Ground grid Z "+i,V(-5,.012f,i),V(5,.012f,i),.014f,Slate);
            var camera=Group("Illustrative scene camera",V(-3,2.6f,-2.3f));
            Block("Camera body",Vector3.zero,V(.7f,.5f,.45f),Gold,camera);
            var lens=Orb("Camera lens",V(0,0,.3f),.25f,Aqua,camera);
            var screen=Block("One sampled screen pixel",V(-1.8f,1.8f,-1.25f),V(.18f,.18f,.05f),Gold);
            var point=Orb("Reconstructed ground point",V(.6f,.08f,.4f),.18f,Aqua);
            var ray=Bar("View ray and sampled depth",camera.position,point.position,.045f,Gold);
            var volume=Group("Decal box local coordinates",V(.6f,0,.4f));
            var edges=new Transform[12];int e=0;
            for(int y=0;y<2;y++)for(int x=0;x<2;x++)edges[e++]=Bar("Box Z edge",V((x*2-1)*1.4f,y*1.6f,-1),V((x*2-1)*1.4f,y*1.6f,1),.04f,Aqua);
            for(int y=0;y<2;y++)for(int z=0;z<2;z++)edges[e++]=Bar("Box X edge",V(-1.4f,y*1.6f,(z*2-1)),V(1.4f,y*1.6f,(z*2-1)),.04f,Aqua);
            for(int x=0;x<2;x++)for(int z=0;z<2;z++)edges[e++]=Bar("Box Y edge",V((x*2-1)*1.4f,0,(z*2-1)),V((x*2-1)*1.4f,1.6f,(z*2-1)),.04f,Aqua);
            foreach(var edge in edges){edge.SetParent(volume,false);}
            var stamps=new Transform[49];
            for(int j=0;j<7;j++)for(int i=0;i<7;i++)stamps[j*7+i]=Block("Sampled pattern cell",V(0,.035f,0),V(.29f,.035f,.21f),Red);
            var rejected=Orb("Outside volume point",V(3.1f,.09f,.4f),.18f,Slate);
            var inside=Ring("Surface point inside box",point.position,.25f,Aqua);
            // Ground intersection supplies known teaching depth; the screen pixel and inverse
            // projection then reconstruct exactly the same point. This is not a GPU timing claim.
            var referenceObject=new GameObject("Mathematical projection camera");referenceObject.transform.SetParent(stage,false);
            var projection=referenceObject.AddComponent<Camera>();projection.enabled=false;projection.fieldOfView=55;projection.aspect=1.5f;projection.nearClipPlane=.1f;projection.farClipPlane=30;
            return t=>{
                var target=V(.6f,.035f,.4f);
                float orbit=Second?Range(t,.08f,.68f):0;
                camera.position=V(Mathf.Lerp(-3,3,orbit),2.6f,-2.3f);camera.LookAt(target);
                projection.transform.SetPositionAndRotation(camera.position,camera.rotation);
                var pixel=projection.WorldToViewportPoint(target);
                var reconstructed=projection.ViewportToWorldPoint(pixel);
                point.position=reconstructed+V(0,.07f,0);
                screen.position=Vector3.Lerp(camera.position,target,.30f);screen.rotation=camera.rotation;
                Segment(ray,camera.position,reconstructed,.045f);
                // Camera changes, but the decal stays fixed as the narration demonstrates.
                volume.position=V(.6f,0,.4f);
                bool showVolume=Second||t>.60f;
                volume.gameObject.SetActive(showVolume);
                for(int j=0;j<7;j++)for(int i=0;i<7;i++){
                    int k=j*7+i;float x=(i-3)*.31f,z=(j-3)*.22f;
                    bool painted=x*x/1.0f+z*z/.45f<1&&((i+j)%4!=0);
                    stamps[k].position=volume.position+V(x,.035f,z);
                    stamps[k].gameObject.SetActive(painted&&(Second||t>.72f));
                }
                bool accepted=Mathf.Abs(point.position.x-volume.position.x)<=1.4f&&Mathf.Abs(point.position.z-volume.position.z)<=1;
                Tint(point,accepted?Aqua:Slate);inside.position=point.position;inside.gameObject.SetActive(showVolume&&accepted);
                rejected.gameObject.SetActive(showVolume);
                screen.gameObject.SetActive(Second||t>.12f);ray.gameObject.SetActive(Second||t>.28f);point.gameObject.SetActive(Second||t>.43f);
            };
        }

        Action<float> ReviewBlessing34()
        {
            Floor("Equal fragment count comparisons",0,0,11,7,0,Slate);
            var heroes=new[]{Pawn("Earlier progression",V(-2.4f,.025f,-1),Gold),Pawn("More early benefit",V(2.4f,.025f,-1),Aqua)};
            var benefit=new Transform[2];var protection=new Transform[2];var fragments=new Transform[2,4];
            for(int i=0;i<2;i++){
                float x=i==0?-2.4f:2.4f;
                benefit[i]=Block("Illustrative attack benefit",V(x-1,.2f,1),V(.1f,.25f,.35f),Red);
                protection[i]=Block("Illustrative protection benefit",V(x-1,.2f,1.8f),V(.1f,.25f,.35f),Aqua);
                for(int j=0;j<4;j++)fragments[i,j]=Orb("Equal collected fragment "+j,V(x-1+j*.65f,.2f,-2.2f),.24f,Slate);
            }
            FrameCamera(V(.5f,6.5f,-9),V(0,.55f,0),4.5f);
            return t=>{
                int count=Second?2:Mathf.Clamp(Mathf.FloorToInt(Range(t,.08f,.78f)*4)+1,1,4);
                for(int i=0;i<2;i++){
                    float x=i==0?-2.4f:2.4f,level=count/4f;
                    float value=i==0?level*level:Mathf.Sqrt(level);
                    for(int j=0;j<4;j++)Tint(fragments[i,j],j<count?Gold:Slate);
                    foreach(var bar in new[]{benefit[i],protection[i]}){bar.localScale=V(2.2f*value,.25f,.35f);bar.position=V(x-1+1.1f*value,.2f,bar.position.z);}
                    heroes[i].position=V(x,.025f,Mathf.Lerp(-1.4f,-.7f,Range(t,.10f,.62f)));
                }
            };
        }

        Action<float> ReviewAttackChoice35()
        {
            Floor("Persistent same enemy same arena",0,0,11,7,0,Slate);
            var attacker=ObservedRig("Same enemy choosing an action",V(1,.025f,0),Red);attacker.FixedFacing=true;
            var player=ObservedRig("Only distance changes first",V(-.6f,.025f,0),Gold);player.FixedFacing=true;
            attacker.Root.rotation=Quaternion.Euler(0,-90,0);player.Root.rotation=Quaternion.Euler(0,90,0);
            ObservedHandTool(attacker,Paper,1.15f);
            var distance=Bar("Measured current distance",player.Root.position,attacker.Root.position,.07f,Gold);
            var choices=new[]{Block("Nearby short attack candidate",V(-1,.2f,2.3f),V(1.4f,.3f,.7f),Slate),Block("Approaching attack candidate",V(1,.2f,2.3f),V(1.4f,.3f,.7f),Slate)};
            var cursor=Orb("Selected candidate",V(-1,.6f,2.3f),.3f,Gold);
            FrameCamera(V(.8f,6.3f,-9),V(0,.6f,.15f),4.5f);
            return t=>{
                bool trial2=t>=.50f;float u=trial2?Range(t,.54f,.95f):Range(t,.04f,.44f);
                float playerX=Second?-.6f:(trial2?-3.3f:-.6f);
                player.Root.position=V(playerX,.025f,0);
                int action=trial2?1:0;
                cursor.position=V(action==0?-1:1,.6f,2.3f);
                for(int i=0;i<2;i++)Tint(choices[i],i==action?Aqua:Slate);
                float approach=action==1?Range(u,.30f,.66f):0;
                attacker.Root.position=V(Mathf.Lerp(1,playerX+.9f,approach),.025f+(action==1?Mathf.Sin(approach*Mathf.PI)*.45f:0),0);
                attacker.Cast=Range(u,.46f,.73f)*(1-Range(u,.86f,1));
                if(action==0)attacker.Root.rotation=Quaternion.Euler(0,-90+Mathf.Sin(attacker.Cast*Mathf.PI)*35,0);
                else attacker.Root.rotation=Quaternion.Euler(0,-90,0);
                Segment(distance,player.Root.position+V(0,.08f,-.6f),attacker.Root.position+V(0,.08f,-.6f),.07f);
            };
        }

        Action<float> ReviewSeparateWorlds36()
        {
            Floor("Host world",-2.7f,0,4.8f,5.2f,0,Slate);
            Floor("Guest world",2.7f,0,4.8f,5.2f,0,Slate);
            GroundGate("Host matching landmark",V(-2.7f,0,1.7f),1.4f,1.6f,Paper);
            GroundGate("Guest matching landmark",V(2.7f,0,1.7f),1.4f,1.6f,Paper);
            var host=Pawn("Host in own world",V(-3.2f,.025f,-.7f),Gold);
            var guest=Pawn("Guest in own world",V(2.2f,.025f,-.7f),Aqua);
            var signGuest=Ring("Guest places sign",V(2.8f,.07f,-1.3f),.38f,Gold);
            var signHost=Ring("Host reveals corresponding sign",V(-2.6f,.07f,-1.3f),.38f,Gold);
            var reveal=Orb("Host revealing item",V(-3.2f,1.15f,-.7f),.25f,Aqua);
            var selection=Bar("Host selects visible sign",V(-3.2f,1,-.7f),V(-2.6f,.07f,-1.3f),.05f,Gold);
            var link=Bar("Invitation between separate worlds",V(2.8f,.12f,-1.3f),V(-2.6f,.12f,-1.3f),.07f,Aqua);
            var foe=Pawn("Enemy in host world",V(-2.7f,.025f,.7f),Red);
            FrameCamera(V(.4f,7,-10),V(0,.65f,0),4.8f);
            return t=>{
                signGuest.gameObject.SetActive(t>.16f);signHost.gameObject.SetActive(t>.38f);
                reveal.gameObject.SetActive(t>.30f&&t<.45f);selection.gameObject.SetActive(t>.49f&&t<.65f);link.gameObject.SetActive(t>.55f&&t<.73f);
                guest.position=Vector3.Lerp(V(2.2f,.025f,-.7f),V(-1.65f,.025f,-.5f),Range(t,.60f,.77f));
                host.position=Vector3.Lerp(V(-3.2f,.025f,-.7f),V(-3.5f,.025f,.3f),Range(t,.80f,.96f));
                if(t>.80f)guest.position=Vector3.Lerp(V(-1.65f,.025f,-.5f),V(-1.8f,.025f,.7f),Range(t,.80f,.96f));
                foe.LookAt(V(host.position.x,foe.position.y,host.position.z));
            };
        }
    }
}
