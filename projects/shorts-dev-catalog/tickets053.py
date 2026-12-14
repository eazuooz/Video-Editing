"""Four-ticket tutorial. Compare waiting times, keeping the long-run success rate explicit."""
from itertools import product
from math import fsum

TARGET=1/4


def draw(bag,slot,replace=False):
    if not 0<=slot<len(bag):
        raise IndexError(slot)
    return bag[slot],bag if replace else bag[:slot]+bag[slot+1:]


def droughts():
    # One star among four tickets. Its position in a fresh bag has four possibilities.
    for old,new in product(range(4),repeat=2):
        yield (old,new),3-old+new


def law(coefficient):
    """First success on try n requires n-1 earlier failures."""
    if not 0<coefficient<=1:
        raise ValueError(coefficient)
    rest=1.
    mass=[]
    while rest>0:
        n=len(mass)+1
        chance=min(1.,coefficient*n)
        mass.append(rest*chance)
        rest*=1.-chance
    return mass


def mean(mass):
    return fsum(n*p for n,p in enumerate(mass,1))


def find_coefficient():
    # Boundary c=1/32 is already well below the needed value, with a finite mean above 4.
    low,high=1/32,TARGET
    assert mean(law(low))>1/TARGET>mean(law(high))
    for _ in range(52):
        mid=(low+high)/2
        if mean(law(mid))>1/TARGET:
            low=mid
        else:
            high=mid
    return (low+high)/2


def fail_after(n,chance=TARGET):
    if not isinstance(n,int) or n<0 or not 0<chance<=1:
        raise ValueError((n,chance))
    return (1-chance)**n


def cap_at_four():
    return [fail_after(n)*TARGET for n in range(3)]+[fail_after(3)]


def experiment():
    c=find_coefficient()
    variable=law(c)
    fixed=[fail_after(n)*TARGET for n in range(len(variable))]
    return dict(
        constant=dict(first=fixed,tail=fail_after(len(fixed)),mean=1/TARGET,
                      variance=(1-TARGET)/TARGET**2,afterEight=fail_after(8)),
        increasing=dict(first=variable,tail=0,mean=mean(variable),start=c,
                        variance=fsum(p*(n-1/TARGET)**2 for n,p in enumerate(variable,1)),
                        afterEight=fsum(variable[8:])),
        guaranteed=dict(first=cap_at_four(),mean=mean(cap_at_four())),
        bag=dict(gaps=[k for _,k in droughts()],maximum=max(k for _,k in droughts())))


if __name__=='__main__':
    print(experiment())
