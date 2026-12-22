#pragma once
#include <map>
#include <cstring>

// Blender 4.5, 64-bit little endian. Each CWB79BL1 block is a native int
// array on the scene's Text datablock. Physical BHead order is irrelevant.
struct SceneSlice79 {
    uint64_t offset;
    const unsigned char *data;
    uint32_t length;
};
struct SceneFile79 {
    uint64_t length=0;
    vector<SceneSlice79> slices;
};
class SceneReader {
    const SceneFile79 *file=nullptr;
    size_t piece=0, pos=0;
public:
    SceneReader(std::nullptr_t=nullptr){}
    explicit SceneReader(const SceneFile79 *f):file(f){}
    explicit operator bool() const {return file!=nullptr;}
    size_t read(void *target,size_t unit,size_t count){
        if(!file||!unit||!count) return 0;
        if(count>SIZE_MAX/unit)die("Invalid size in scene");
        auto out=static_cast<unsigned char*>(target);
        size_t left=unit*count;
        while(left && piece<file->slices.size()){
            const auto &p=file->slices[piece];
            size_t n=min(left,p.length-pos);
            memcpy(out,p.data+pos,n);
            pos+=n;out+=n;left-=n;
            if(pos==p.length){pos=0;piece++;}
        }
        if(left)die("Truncated embedded game data");
        return count;
    }
    void finish(){
        if(!file || piece!=file->slices.size() || pos)die("Unconsumed embedded game data");
        file=nullptr;
    }
};
class ScenePack79 {
    const unsigned char *base=nullptr;
    map<wstring,SceneFile79> assets;
    template<class T> static T number(const unsigned char *p){
        T result;memcpy(&result,p,sizeof(T));return result;
    }
    static uint32_t checksum(const unsigned char* p,uint32_t n){
        static const auto lut=[](){
            array<uint32_t,256> t{};
            for(unsigned i=0;i<256;++i){
                uint32_t x=i;for(int k=0;k<8;++k)x=(x>>1)^((x&1)?0xedb88320U:0U);
                t[i]=x;
            }
            return t;
        }();
        uint32_t c=0xffffffffU;
        while(n--)c=lut[(c^*p++)&255]^(c>>8);
        return ~c;
    }
    void add(const unsigned char *p,uint32_t size){
        wchar_t name[96]{};
        if(!p[8]||p[103]||!MultiByteToWideChar(CP_UTF8,MB_ERR_INVALID_CHARS,
            reinterpret_cast<const char*>(p+8),-1,name,96))die("Invalid asset name");
        uint64_t total=number<uint64_t>(p+104),offset=number<uint64_t>(p+112);
        uint32_t n=number<uint32_t>(p+120);
        auto &a=assets[name];
        if(!n || n!=size-128 || offset>total || n>total-offset ||
           (a.length && total!=a.length) || assets.size()>42 || a.slices.size()>=256)
            die("Invalid Blender scene block");
        if(test && checksum(p+128,n)!=number<uint32_t>(p+124))die("Scene checksum failed");
        a.length=total;a.slices.push_back({offset,p+128,n});
    }
public:
    ScenePack79(const ScenePack79&)=delete;
    ScenePack79& operator=(const ScenePack79&)=delete;
    ScenePack79(){
        HANDLE file=CreateFileW(L"../Blender模型/清水湾79_生活实验室与咖啡廊.blend",
            GENERIC_READ,FILE_SHARE_READ,nullptr,OPEN_EXISTING,FILE_ATTRIBUTE_NORMAL,nullptr);
        if(file==INVALID_HANDLE_VALUE){
            if(!test)MessageBoxW(win,L"找不到游戏模型。请保留项目根目录下的 Blender模型 文件夹和其中的 清水湾79_生活实验室与咖啡廊.blend。",L"清水湾 79",MB_ICONERROR);
            test=true;die("Cannot open the 79 .blend in Blender models");
        }
        LARGE_INTEGER length{};
        if(!GetFileSizeEx(file,&length)||length.QuadPart<36)die("Invalid scene file size");
        HANDLE mapping=CreateFileMappingW(file,nullptr,PAGE_READONLY,0,0,nullptr);
        CloseHandle(file);
        if(!mapping)die("Cannot map scene");
        base=static_cast<const unsigned char*>(MapViewOfFile(mapping,FILE_MAP_READ,0,0,0));
        CloseHandle(mapping);
        if(!base)die("Cannot read scene");
        if(memcmp(base,"BLENDER-v",9))die("Use the uncompressed 64-bit Blender 4.5 model");
        const size_t len=size_t(length.QuadPart);
        size_t off=12;bool ended=false;
        while(len-off>=24){
            auto p=base+off;
            uint32_t n=number<uint32_t>(p+4);
            off+=24;
            if(n>len-off)die("Truncated Blender block");
            if(!memcmp(p,"ENDB",4)){ended=true;break;}
            if(n>=128 && !memcmp(p,"DATA",4) && !memcmp(base+off,"CWB79BL1",8))
                add(base+off,n);
            off+=n;
        }
        if(!ended || assets.size()!=42)die("Incomplete 79 scene in Blender model");
        for(auto &entry:assets){
            auto &a=entry.second;
            sort(a.slices.begin(),a.slices.end(),[](auto& x,auto& y){return x.offset<y.offset;});
            uint64_t at=0;
            for(auto &slice:a.slices){
                if(slice.offset!=at)die("Overlapping or missing scene blocks");
                at+=slice.length;
            }
            if(at!=a.length)die("Incomplete game scene");
        }
        fprintf(logf42,"Blender 79: %zu embedded assets%s\n",assets.size(),test?" verified":"");fflush(logf42);
    }
    ~ScenePack79(){if(base)UnmapViewOfFile(base);}
    SceneReader open(const wchar_t *name)const{
        auto it=assets.find(name);
        if(it==assets.end())die("Missing embedded asset");
        return SceneReader(&it->second);
    }
};
