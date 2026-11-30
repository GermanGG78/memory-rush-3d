import {config} from './config.js';
export const cloudConfigured=()=>/^https:\/\/[a-z\d-]+\.supabase\.co\/?$/i.test(config.supabaseUrl.trim()) && config.publishableKey.startsWith('sb_publishable_');
export class CloudGame {
  constructor(){if(!cloudConfigured())throw Error('Supabase no está configurado.');this.mode='cloud';this.session_id=null;}
  async rpc(name, params={}) {
    const controller=new AbortController();const timer=setTimeout(()=>controller.abort(),12000);
    try {
      const response=await fetch(`${config.supabaseUrl.replace(/\/$/,'')}/rest/v1/rpc/${name}`, {
        method:'POST',headers:{'Content-Type':'application/json','Accept':'application/json','apikey':config.publishableKey},
        body:JSON.stringify(params),signal:controller.signal,cache:'no-store'
      });
      let data;try{data=await response.json()}catch{data=null}
      if(!response.ok) throw new Error(data?.message||data?.details||`Error de servidor (${response.status})`);
      return data;
    } catch(error){if(error.name==='AbortError')throw Error('No se pudo conectar a la nube (tiempo de espera).');throw error;}
    finally{clearTimeout(timer);}
  }
  async start(alias) {
    const data=await this.rpc('memory_start',{p_alias:alias});
    this.session_id=data.session_id; sessionStorage.setItem('memoryRushCloudSession',this.session_id);
    return data;
  }
  async restore() {
    const id=sessionStorage.getItem('memoryRushCloudSession');if(!id)return null;
    this.session_id=id;let data;
    try{data=await this.state();}catch(error){this.session_id=null;sessionStorage.removeItem('memoryRushCloudSession');throw error;}
    if(data.finished)sessionStorage.removeItem('memoryRushCloudSession');return data;
  }
  async state(){return this.rpc('memory_state',{p_session:this.session_id});}
  async flip(index){return this.rpc('memory_flip',{p_session:this.session_id,p_index:index});}
  async pause(){return this.rpc('memory_pause',{p_session:this.session_id,p_pause:true});}
  async resume(){return this.rpc('memory_pause',{p_session:this.session_id,p_pause:false});}
  async abandon(){let d=await this.rpc('memory_abandon',{p_session:this.session_id});sessionStorage.removeItem('memoryRushCloudSession');return d;}
  async leaderboard(){return this.rpc('memory_top10');}
}
