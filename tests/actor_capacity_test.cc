// Int16List and Array<T> at their real bounds. tests/test_actor_capacity.py compiles this against
// the production headers with assertions on and off, and runs one case per process:
// argv[1] names the case. A failed assertion exits 3, FatalError exits 1, success exits 0.
#include <cpplib/array.hp>
#include <cpplib/int16li.hp>
#include <cstring>

Memory testMemory;
#define CHECK(x) do { if(!(x)) { fprintf(stderr,"CHECK %s line %d\n",#x,__LINE__); exit(9); } } while(0)

int main(int, char** argv)
{
	const char* c = argv[1];
	if (!strcmp(c,"list"))				// more than the old 5,000 entries, and the highest index there is
	{
		Int16List list; list.Construct(testMemory,12000);
		for (int i=1;i<=11999;++i) list.Add(i);
		list.Add(32767);
		CHECK(list.Size()==12000 && list[0]==1 && list[11999]==32767);
		CHECK(list.IsInList(32767));
		list.Remove(7); list.RemoveIfInList(8); list.Add(9999);	// a freed hole is reused
		int n=0, last=0;
		for (Int16ListIter i(list); !i.Empty(); ++i) { last=*i; ++n; }
		CHECK(n==11999 && last==32767);
	}
	else if (!strcmp(c,"list-full"))	{ Int16List l; l.Construct(testMemory,3); for(int i=1;i<=4;++i) l.Add(i); }
	else if (!strcmp(c,"list-high"))	{ Int16List l; l.Construct(testMemory,3); l.Add(32768); }
	else if (!strcmp(c,"list-zero"))	{ Int16List l; l.Construct(testMemory,3); l.Add(0); }
	else if (!strcmp(c,"array"))		// more than the old 10,000 entries, with a legal end iterator
	{
		Array<int> a; a.SetMax(12000,&testMemory);
		a.Validate();
		for (int i=0;i<12000;++i) a.Add(i);
		a.Validate();
		CHECK(a.Size()==12000 && a[11999]==11999);
		int n=0;
		for (ArrayIter<int> i=a.begin(); !(i==a.end()); ++i) { CHECK(*i==n); ++n; }
		CHECK(n==12000 && a.end().Empty());
		const Array<int>& k=a; n=0;
		for (ArrayIterConst<int> i=k.begin(); !(i==k.end()); ++i) { CHECK(*i==n); ++n; }
		CHECK(n==12000 && k.end().Empty());
	}
	else if (!strncmp(c,"level",5))		{ long long o,t; sscanf(c,"level:%lld:%lld",&o,&t); RequireActorIndices(o,t); }
	else if (!strncmp(c,"range",5))		{ long long v,m; sscanf(c,"range:%lld:%lld",&v,&m); RequireLevelIndex("room 2","object",v,m); }
	else return 8;
	return 0;
}
