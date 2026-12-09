#include <cuda_runtime.h>
#include <cuda_bf16.h>
#include <mma.h>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <cstdint>
using namespace nvcuda;
#define CK(call) do { auto e=(call); if(e!=cudaSuccess){fprintf(stderr,"CUDA error line %d: %s\n",__LINE__,cudaGetErrorString(e));exit(2);} }while(0)
__global__ void sm_check(unsigned* seen,unsigned* out){
    unsigned sm; asm("mov.u32 %0, %%smid;":"=r"(sm));
    if(threadIdx.x==0 && sm<1024) atomicExch(seen+sm,1u);
    unsigned x=threadIdx.x+1;
    #pragma unroll 1
    for(int j=0;j<10000;j++)x=x*1664525u+1013904223u;
    out[blockIdx.x*blockDim.x+threadIdx.x]=x;
}
__global__ void bf16_check(const __nv_bfloat16* a,const __nv_bfloat16* b,float* out){
    wmma::fragment<wmma::matrix_a,16,16,16,__nv_bfloat16,wmma::row_major> af;
    wmma::fragment<wmma::matrix_b,16,16,16,__nv_bfloat16,wmma::col_major> bf;
    wmma::fragment<wmma::accumulator,16,16,16,float> cf;
    wmma::load_matrix_sync(af,a,16);wmma::load_matrix_sync(bf,b,16);
    wmma::fill_fragment(cf,0.0f);wmma::mma_sync(cf,af,bf,cf);
    wmma::store_matrix_sync(out,cf,16,wmma::mem_row_major);
}
int main(){
    int count;CK(cudaGetDeviceCount(&count));if(count!=1){fprintf(stderr,"Require one explicitly selected GPU\n");return 2;}
    CK(cudaSetDevice(0));cudaDeviceProp p{};CK(cudaGetDeviceProperties(&p,0));char bus[32];CK(cudaDeviceGetPCIBusId(bus,sizeof(bus),0));
    int width,clk,l2;CK(cudaDeviceGetAttribute(&width,cudaDevAttrGlobalMemoryBusWidth,0));CK(cudaDeviceGetAttribute(&clk,cudaDevAttrMemoryClockRate,0));CK(cudaDeviceGetAttribute(&l2,cudaDevAttrL2CacheSize,0));
    printf("{\n\"name\":\"%s\",\n\"pci_bus\":\"%s\",\n\"compute_major\":%d,\n\"compute_minor\":%d,\n\"sm_count\":%d,\n\"global_memory_bytes\":%zu,\n\"memory_bus_bits\":%d,\n\"memory_clock_khz\":%d,\n\"l2_bytes\":%d,\n",p.name,bus,p.major,p.minor,p.multiProcessorCount,p.totalGlobalMem,width,clk,l2);
    if(p.major!=8 || p.minor!=6 || p.multiProcessorCount!=82 || width!=384 || p.pciBusID!=33){fprintf(stderr,"Unexpected GPU configuration\n");return 3;}
    unsigned *seen,*out;int blocks=p.multiProcessorCount*8;size_t n=blocks*256;
    CK(cudaMalloc(&seen,1024*sizeof(unsigned)));CK(cudaMalloc(&out,n*sizeof(unsigned)));CK(cudaMemset(seen,0,1024*sizeof(unsigned)));CK(cudaMemset(out,0,n*sizeof(unsigned)));
    sm_check<<<blocks,256>>>(seen,out);CK(cudaGetLastError());CK(cudaDeviceSynchronize());
    std::vector<unsigned> hs(1024),ho(n);CK(cudaMemcpy(hs.data(),seen,hs.size()*sizeof(unsigned),cudaMemcpyDeviceToHost));CK(cudaMemcpy(ho.data(),out,n*sizeof(unsigned),cudaMemcpyDeviceToHost));
    unsigned expected[256];for(int i=0;i<256;i++){unsigned x=i+1;for(int j=0;j<10000;j++)x=x*1664525u+1013904223u;expected[i]=x;}
    size_t errors=0;for(size_t i=0;i<n;i++)if(ho[i]!=expected[i%256])errors++;
    int observed=0;printf("\"observed_sm_ids\":[");for(int i=0;i<1024;i++)if(hs[i]){printf("%s%d",observed?",":"",i);observed++;}printf("],\n\"observed_sm_count\":%d,\n\"integer_results_checked\":%zu,\n\"integer_mismatches\":%zu,\n",observed,n,errors);
    __nv_bfloat16 *da,*db;float* dc;std::vector<__nv_bfloat16> h(256,__float2bfloat16(1.0f));std::vector<float> hc(256);
    CK(cudaMalloc(&da,256*sizeof(__nv_bfloat16)));CK(cudaMalloc(&db,256*sizeof(__nv_bfloat16)));CK(cudaMalloc(&dc,256*sizeof(float)));
    CK(cudaMemcpy(da,h.data(),256*sizeof(__nv_bfloat16),cudaMemcpyHostToDevice));CK(cudaMemcpy(db,h.data(),256*sizeof(__nv_bfloat16),cudaMemcpyHostToDevice));
    bf16_check<<<1,32>>>(da,db,dc);CK(cudaGetLastError());CK(cudaDeviceSynchronize());CK(cudaMemcpy(hc.data(),dc,256*sizeof(float),cudaMemcpyDeviceToHost));
    int tensor_errors=0;for(auto x:hc)if(x!=16.0f)tensor_errors++;
    bool ok=errors==0&&tensor_errors==0&&observed==82;
    printf("\"bf16_tensor_outputs_checked\":256,\n\"bf16_tensor_mismatches\":%d,\n\"status\":\"%s\"\n}\n",tensor_errors,ok?"PASS":"FAIL");
    CK(cudaFree(da));CK(cudaFree(db));CK(cudaFree(dc));CK(cudaFree(seen));CK(cudaFree(out));return ok?0:4;
}
